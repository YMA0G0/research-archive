"""Model architectures M0-M6 for the PDO-lesion pilot.

Shared interface: ``forward(x, q=None, return_intermediates=False,
gt_override=None, agg_mode=None) -> logits_map (B,1,H,W)`` (or
``(logits_map, dict)`` when ``return_intermediates=True``).

The readout is deliberately tiny:
  * ``affine``: per-pixel ``a * log(S_p + eps) + b`` with two learnable scalars
    (per-scale-agnostic); this cannot carry detection by itself.
  * ``conv1x1``: 1x1 conv over the J per-scale magnitude maps.

All gradient flow is preserved (no ``.item()`` / detach in the forward path).
"""
from __future__ import annotations

import math
from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from pdo_lesion.ops.grid import build_band_basis
from pdo_lesion.ops.gains import positive_gains, context_normalize
from pdo_lesion.ops.pdo import pdo_apply_from_basis
from pdo_lesion.ops.wavelets import build_wavelet_bank, wavelet_coeffs
from pdo_lesion.ops.aggregate import aggregate


def capacity_preset(name: str) -> tuple[int, int]:
    """Return ``(width, depth)`` for a capacity preset."""
    presets = {"small": (24, 3), "medium": (32, 4), "large": (48, 5)}
    return presets[name]


class SmallCNN(nn.Module):
    """Small CNN trunk: ``depth`` 3x3 conv blocks, each ``width`` channels."""

    def __init__(self, in_channels: int = 1, width: int = 24, depth: int = 3):
        super().__init__()
        layers, c = [], in_channels
        for _ in range(depth):
            layers += [nn.Conv2d(c, width, 3, padding=1), nn.ReLU(inplace=True)]
            c = width
        self.trunk = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.trunk(x)


class PDOBase(nn.Module):
    """Common interface for M0-M6."""

    model_name: str

    def cnn_features(self, q: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError

    def parameter_count(self) -> int:
        return sum(p.numel() for p in self.parameters())

    def forward(
        self,
        x: torch.Tensor,
        q: Optional[torch.Tensor] = None,
        return_intermediates: bool = False,
        gt_override: Optional[torch.Tensor] = None,
        agg_mode: Optional[str] = None,
    ) -> torch.Tensor | Tuple[torch.Tensor, dict]:
        raise NotImplementedError


class _BasisCache(nn.Module):
    """Mixin providing a cached :class:`BandBasis` per spatial size."""

    def _init_basis(self, kappa: float, sigma: float) -> None:
        self.kappa = float(kappa)
        self.sigma = float(sigma)
        self.register_buffer("_H", torch.tensor(-1, dtype=torch.int64))
        self.register_buffer("_W", torch.tensor(-1, dtype=torch.int64))

    def _basis(self, H: int, W: int, device, dtype):
        if self._H.item() != H or self._W.item() != W:
            self._cached_basis = build_band_basis(
                self.kappa, self.sigma, math.pi * math.sqrt(2.0), H, W,
                device=device, dtype=dtype,
            )
            self._H.fill_(H)
            self._W.fill_(W)
        return self._cached_basis

    def _rho(self, K: int, basis, device, dtype, mode: str) -> torch.Tensor:
        if mode == "adaptive":
            return 3.0 * torch.exp(-basis.centers.to(device=device, dtype=dtype))
        return 3.0 * torch.ones(K, device=device, dtype=dtype)


class _AffineReadout(nn.Module):
    """Per-pixel ``a*log(S+eps)+b`` with learnable scalars (scale-agnostic)."""

    def __init__(self, eps: float = 1e-4):
        super().__init__()
        self.a = nn.Parameter(torch.ones(()))
        self.b = nn.Parameter(torch.zeros(()))
        self.eps = eps

    def forward(self, S: torch.Tensor) -> torch.Tensor:
        # Sign-safe log: for magnitude aggregation S>=0 this is exactly
        # a*log(S+eps)+b; for signed 'linear_sum' it preserves the sign while
        # avoiding log of a negative number.
        signed = torch.sign(S) * torch.log1p(S.abs() / self.eps)
        return self.a * signed + self.b


# ---------------------------------------------------------------------------
# Shared PDO core used by M0-family models
# ---------------------------------------------------------------------------
def _pdo_core(
    model,
    x: torch.Tensor,
    gt: torch.Tensor,
    basis,
    agg_mode: Optional[str],
    default_agg: str = "lp",
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, dict]:
    """Apply PDO -> wavelets -> aggregation. Returns (logits_field, S, W_c, extra)."""
    B, C, H, W = x.shape
    A = pdo_apply_from_basis(x, gt, basis, m=0, pad=0, pad_mode="reflect")
    bank = build_wavelet_bank(H, W, device=x.device, dtype=x.dtype)
    W_c = wavelet_coeffs(A, bank)  # (B,J,H,W)
    mags = W_c.abs()
    mode = agg_mode or default_agg
    S = aggregate(W_c, mode=mode, p=2.0)  # (B,1,H,W); 'linear_sum' is signed
    extra = {"A": A, "bank": bank, "W": W_c, "mags": mags, "agg_mode": mode}
    if model.readout_mode == "affine":
        logits = model.readout_layer(S)
    else:  # conv1x1 over per-scale magnitude maps
        logits = model.readout_conv(mags)
    return logits, S, W_c, extra


# ---------------------------------------------------------------------------
# M0 : PDOFull
# ---------------------------------------------------------------------------
class M0(PDOBase, _BasisCache):
    """M0 : CNN -> spatial gains per band -> PDO -> wavelet -> lp -> tiny readout."""

    model_name = "M0"

    def __init__(self, kappa=1.0, sigma=0.5, gamma=0.5, eps=1e-4,
                 rho_mode="fixed", K=4, width=24, depth=3, readout="affine"):
        super().__init__()
        self.name = "M0"
        self.gamma, self.eps, self.rho_mode, self.K = gamma, eps, rho_mode, K
        self.width, self.depth, self.readout_mode = width, depth, readout
        self.cnn = SmallCNN(1, width, depth)
        self.g0_head = nn.Conv2d(width, max(K, 16), 1, 1)
        if readout == "affine":
            self.readout_layer = _AffineReadout(eps)
        else:
            self.readout_conv = nn.Conv2d(4, 1, 1, 1)
        self._init_basis(kappa, sigma)

    def cnn_features(self, q):
        return self.cnn(q)

    def _gains(self, x, q):
        B, C, H, W = x.shape
        f = self.cnn_features(q)
        f = F.interpolate(f, size=(H, W), mode="bilinear", align_corners=False)
        basis = self._basis(H, W, x.device, x.dtype)
        K = basis.centers.shape[0]
        g0 = self.g0_head(f)[:, :K]
        g = positive_gains(g0, self.gamma)
        rho = self._rho(K, basis, x.device, x.dtype, self.rho_mode)
        gt = context_normalize(g, rho, self.eps)
        return g0, g, gt, basis

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        if q is None:
            q = x
        if x.shape[1] != 1:
            x = x.mean(1, keepdim=True)
        if q.shape[2:] != x.shape[2:]:
            q = F.interpolate(q, size=x.shape[2:], mode="bilinear", align_corners=False)
        g0, g, gt, basis = self._gains(x, q)
        if gt_override is not None:
            gt = gt_override
        logits, S, W, extra = _pdo_core(self, x, gt, basis, agg_mode)
        if return_intermediates:
            return logits, {
                "cnn_features": self.cnn_features(q), "g0": g0, "g": g, "gt": gt,
                "symbol_envelope": float(basis.envelope.min().item()),
                "A_q_v": extra["A"], "wavelet_coeffs": W, "aggregated": S,
            }
        return logits


# ---------------------------------------------------------------------------
# M1 : PDOIdentity (a = 1, no CNN)
# ---------------------------------------------------------------------------
class M1(PDOBase, _BasisCache):
    """M1 : gains fixed to 1 (pure wavelet/energy baseline)."""

    model_name = "M1"

    def __init__(self, K=4, readout="affine"):
        super().__init__()
        self.name, self.K, self.readout_mode = "M1", K, readout
        if readout == "affine":
            self.readout_layer = _AffineReadout()
        else:
            self.readout_conv = nn.Conv2d(4, 1, 1, 1)
        self._init_basis(1.0, 0.5)

    def cnn_features(self, q):
        return torch.zeros(1, device=q.device)

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        B, C, H, W = x.shape
        if C != 1:
            x = x.mean(1, keepdim=True)
        basis = self._basis(H, W, x.device, x.dtype)
        gt = torch.ones(B, self.K, H, W, device=x.device, dtype=x.dtype)
        logits, S, Wc, extra = _pdo_core(self, x, gt, basis, agg_mode)
        if return_intermediates:
            return logits, {"gt": gt, "A_q_v": extra["A"], "wavelet_coeffs": Wc, "aggregated": S}
        return logits


# ---------------------------------------------------------------------------
# M2 : PDOGlobalBands (learned per-band scalars, no CNN, no spatial structure)
# ---------------------------------------------------------------------------
class M2(PDOBase, _BasisCache):
    """M2 : learned per-band scalars broadcast over space (tests the 'spatial' part)."""

    model_name = "M2"

    def __init__(self, K=4, readout="affine"):
        super().__init__()
        self.name, self.K, self.readout_mode = "M2", K, readout
        self.band_logits = nn.Parameter(torch.zeros(K))
        if readout == "affine":
            self.readout_layer = _AffineReadout()
        else:
            self.readout_conv = nn.Conv2d(4, 1, 1, 1)
        self._init_basis(1.0, 0.5)

    def cnn_features(self, q):
        return torch.zeros(1, device=q.device)

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        B, C, H, W = x.shape
        if C != 1:
            x = x.mean(1, keepdim=True)
        basis = self._basis(H, W, x.device, x.dtype)
        gt = F.softplus(self.band_logits).reshape(1, -1, 1, 1).expand(B, -1, H, W)
        if gt_override is not None:
            gt = gt_override
        logits, S, Wc, extra = _pdo_core(self, x, gt, basis, agg_mode)
        if return_intermediates:
            return logits, {"gt": gt, "A_q_v": extra["A"], "wavelet_coeffs": Wc, "aggregated": S}
        return logits


# ---------------------------------------------------------------------------
# M3 : GatingNoBands (CNN single spatial gain, no log-band structure)
# ---------------------------------------------------------------------------
class M3(PDOBase):
    """M3 : CNN produces one spatial gain map; no log-band structure."""

    model_name = "M3"

    def __init__(self, gamma=0.5, width=24, depth=3, readout="affine", K=4, **kw):
        super().__init__()
        self.name, self.gamma, self.readout_mode = "M3", gamma, readout
        self.cnn = SmallCNN(1, width, depth)
        self.gain_head = nn.Conv2d(width, 1, 1, 1)
        if readout == "affine":
            self.readout_layer = _AffineReadout()
        else:
            self.readout_conv = nn.Conv2d(4, 1, 1, 1)

    def cnn_features(self, q):
        return self.cnn(q)

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        if q is None:
            q = x
        if x.shape[1] != 1:
            x = x.mean(1, keepdim=True)
        B, C, H, W = x.shape
        f = self.cnn_features(q)
        f = F.interpolate(f, size=(H, W), mode="bilinear", align_corners=False)
        g = positive_gains(self.gain_head(f), self.gamma)
        modulated = x * g
        bank = build_wavelet_bank(H, W, device=x.device, dtype=x.dtype)
        Wc = wavelet_coeffs(modulated, bank)
        S = aggregate(Wc, mode=agg_mode or "lp", p=2.0)
        logits = self.readout_layer(S) if self.readout_mode == "affine" else self.readout_conv(Wc.abs())
        if return_intermediates:
            return logits, {"gain": g, "modulated": modulated, "wavelet_coeffs": Wc, "aggregated": S}
        return logits


# ---------------------------------------------------------------------------
# M4 : CNNOnly (parameter matched to M0)
# ---------------------------------------------------------------------------
class M4(PDOBase):
    """M4 : same CNN trunk + per-pixel 1x1 head (parameter-matched to M0)."""

    model_name = "M4"

    def __init__(self, width=24, depth=3, **kw):
        super().__init__()
        self.name, self.width, self.depth = "M4", width, depth
        self.cnn = SmallCNN(1, width, depth)
        self.head = nn.Conv2d(width, 1, 1, 1)

    def cnn_features(self, q):
        return self.cnn(q)

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        if q is None:
            q = x
        f = self.cnn_features(q)
        logits = self.head(f)
        if return_intermediates:
            return logits, {"cnn_features": f}
        return logits

    @staticmethod
    def match_width(m0_params: int, depth: int,
                    candidates=(8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 36, 40, 48, 64)) -> dict:
        """Find the M4 width within 5% of ``m0_params``; return the search record."""
        best = None
        for w in candidates:
            p = M4(width=w, depth=depth).parameter_count()
            rel = abs(p - m0_params) / max(m0_params, 1)
            rec = {"width": w, "params": p, "rel_diff": rel}
            if best is None or rel < best["rel_diff"]:
                best = rec
            if rel <= 0.05:
                return {**rec, "passed": True}
        return {**best, "passed": False}


# ---------------------------------------------------------------------------
# M5 : PDOLinearSum
# ---------------------------------------------------------------------------
class M5(M0):
    """M5 : M0 but signed linear sum over scales instead of lp magnitude."""

    model_name = "M5"

    def __init__(self, **kw):
        kw.pop("agg_mode", None)  # M5 always uses linear_sum in forward
        kw.pop("rho_shared", None)  # not accepted by M0 base
        super().__init__(**kw)
        self.name = "M5"

    def forward(self, x, q=None, return_intermediates=False, gt_override=None, agg_mode=None):
        # Force linear_sum regardless of caller unless explicitly overridden
        return super().forward(x, q, return_intermediates, gt_override, agg_mode or "linear_sum")


# ---------------------------------------------------------------------------
# M6 : PDOFixedRho
# ---------------------------------------------------------------------------
class M6(M0):
    """M6 : M0 with shared (fixed) rho instead of rho_k ~ exp(-t_k)."""

    model_name = "M6"

    def __init__(self, **kw):
        kw["rho_mode"] = "fixed"
        super().__init__(**kw)
        self.name = "M6"


def build_model(name: str, **kw) -> PDOBase:
    """Return the named model instance (exact names M0-M6)."""
    cls = {"M0": M0, "M1": M1, "M2": M2, "M3": M3,
           "M4": M4, "M5": M5, "M6": M6}.get(name)
    if cls is None:
        raise ValueError(f"unknown model {name!r}; expected M0..M6")
    # Drop keys that are not accepted by the constructor to keep config-driven
    # construction robust (e.g. rho_shared for M6).
    import inspect
    sig = inspect.signature(cls.__init__)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return cls(**kw)
    accepted = {k: v for k, v in kw.items() if k in sig.parameters}
    return cls(**accepted)


__all__ = ["SmallCNN", "PDOBase", "M0", "M1", "M2", "M3", "M4", "M5", "M6",
           "build_model", "capacity_preset"]
