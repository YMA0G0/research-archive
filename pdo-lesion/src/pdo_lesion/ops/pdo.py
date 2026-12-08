"""Pseudodifferential operator (PDO) apply, reality residue and band-basis convenience.

Conventions
-----------
* Image ``v``: ``(B, 1, H, W)`` real.
* Gains ``gt``: ``(B, K, H, W)`` real, defined on the *unpadded* grid.
* Symbol ``h``: ``(K, Hp, Wp//2+1)`` real on the *padded* rfft half-grid,
  where ``Hp = H + 2*pad`` and ``Wp = W + 2*pad``.
* Forward: reflect-pad ``v``, ``rfft2(norm='ortho')``, multiply by ``h_k``,
  ``irfft2(..., s=(Hp,Wp), norm='ortho')``, crop back to ``(H, W)``, multiply
  by ``gt_k`` and sum over ``k``.

All functions are differentiable; no global state is used.
"""

from __future__ import annotations

import warnings

import torch
import torch.nn.functional as F

from pdo_lesion.ops.grid import BandBasis, symbol_h

__all__ = [
    "pdo_apply",
    "pdo_apply_from_basis",
    "pdo_reality_residue",
]


def _pad_v(v: torch.Tensor, pad: int, pad_mode: str) -> torch.Tensor:
    if pad <= 0:
        return v
    h, w = v.shape[-2:]
    if pad >= h or pad >= w:
        warnings.warn(
            f"reflect pad {pad} >= spatial dims ({h},{w}); using replicate padding",
            RuntimeWarning,
            stacklevel=3,
        )
        return F.pad(v, (pad, pad, pad, pad), mode="replicate")
    return F.pad(v, (pad, pad, pad, pad), mode=pad_mode)


def pdo_apply(
    v: torch.Tensor,
    gt: torch.Tensor,
    h: torch.Tensor,
    pad: int = 0,
    pad_mode: str = "reflect",
) -> torch.Tensor:
    """Apply :math:`A_q v(x) = \\sum_k gt_k(x)\\,(v \\star h_k)(x)`.

    Parameters
    ----------
    v: ``(B, 1, H, W)`` real input image.
    gt: ``(B, K, H, W)`` real gains on the unpadded grid.
    h: ``(K, Hp, Wp//2+1)`` real symbols on the padded rfft half-grid.
    pad: reflect padding width.
    pad_mode: padding mode (``"reflect"`` default).

    Returns
    -------
    ``(B, 1, H, W)`` real tensor.
    """
    v = torch.as_tensor(v)
    gt = torch.as_tensor(gt)
    h = torch.as_tensor(h)
    if v.dim() != 4:
        raise ValueError(f"v must be (B,C,H,W), got {tuple(v.shape)}")
    if gt.dim() != 4:
        raise ValueError(f"gt must be (B,K,H,W), got {tuple(gt.shape)}")
    B, C, H, W = v.shape
    if gt.shape[0] != B or gt.shape[2] != H or gt.shape[3] != W:
        raise ValueError(
            f"gt shape {tuple(gt.shape)} incompatible with v shape {tuple(v.shape)}"
        )
    K = gt.shape[1]
    Hp, Wp = H + 2 * pad, W + 2 * pad
    expected_cols = Wp // 2 + 1
    if h.shape[0] != K or h.shape[-2] != Hp or h.shape[-1] != expected_cols:
        raise ValueError(
            f"h shape {tuple(h.shape)} must be (K={K}, Hp={Hp}, Wp//2+1={expected_cols})"
        )
    h = h.to(device=v.device, dtype=v.dtype)

    v_pad = _pad_v(v, pad, pad_mode)
    V = torch.fft.rfft2(v_pad, norm="ortho")  # (B, C, Hp, Wp//2+1)
    out = torch.zeros((B, C, H, W), dtype=v.dtype, device=v.device)
    for k in range(K):
        hk = h[k].unsqueeze(0).unsqueeze(0)  # (1,1,Hp,Wp//2+1)
        filt = torch.fft.irfft2(V * hk, s=(Hp, Wp), norm="ortho")  # (B,C,Hp,Wp)
        if pad > 0:
            filt = filt[..., pad : Hp - pad, pad : Wp - pad]
        out = out + gt[:, k : k + 1] * filt
    return out.real


def pdo_apply_from_basis(
    v: torch.Tensor,
    gt: torch.Tensor,
    basis: BandBasis,
    m: int = 0,
    pad: int = 0,
    pad_mode: str = "reflect",
) -> torch.Tensor:
    """PDO apply building the padded symbol from a :class:`BandBasis`."""
    if not isinstance(basis, BandBasis):
        raise TypeError("basis must be a BandBasis instance")
    H, W = v.shape[-2:]
    Hp, Wp = H + 2 * pad, W + 2 * pad
    h_full = symbol_h(
        basis.kappa,
        basis.sigma,
        basis.centers,
        m,
        Hp,
        Wp,
        device=v.device,
        dtype=v.dtype,
    )  # (K, Hp, Wp)
    h = h_full[..., : Wp // 2 + 1]
    return pdo_apply(v, gt, h, pad=pad, pad_mode=pad_mode)


def pdo_reality_residue(
    v: torch.Tensor,
    gt: torch.Tensor,
    basis: BandBasis,
    m: int = 0,
    pad: int = 0,
    pad_mode: str = "reflect",
) -> float:
    """Return ``max |imag(A_q v)|`` using a full complex FFT path.

    The real operator is the real part of this complex field; for real ``v``,
    real even ``h`` and real ``gt`` the imaginary part must vanish up to
    floating-point round-off.
    """
    v = torch.as_tensor(v)
    gt = torch.as_tensor(gt)
    B, C, H, W = v.shape
    if C != 1:
        raise ValueError("reality residue path supports C=1 only")
    K = gt.shape[1]
    Hp, Wp = H + 2 * pad, W + 2 * pad
    v_pad = _pad_v(v, pad, pad_mode)
    V = torch.fft.fft2(v_pad, norm="ortho")  # (B,1,Hp,Wp) complex
    h_full = symbol_h(
        basis.kappa, basis.sigma, basis.centers, m, Hp, Wp,
        device=v.device, dtype=v.dtype,
    )  # (K,Hp,Wp)
    prod = V.unsqueeze(1) * h_full.unsqueeze(0)  # (B,K,Hp,Wp)
    rec = torch.fft.ifft2(prod, norm="ortho")
    im = rec.imag
    if pad > 0:
        im = im[..., pad : Hp - pad, pad : Wp - pad]
    weighted = (gt * im).sum(dim=1)  # (B,H,W)
    return float(weighted.abs().max())
