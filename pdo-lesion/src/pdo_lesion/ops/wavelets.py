"""Radial wavelet bank (Meyer-like, b=2) with scale‑independent L2 normalisation.

Conventions (contract ``ops/wavelets.py``)
-------------------------------------------
* Frequency grid: ``xi = 2*pi*f`` in rad/pixel, on the ``rfft`` half‑grid,
  ``(H, W//2+1)``.  The grid magnitude is ``|xi| = 2*pi*sqrt(fx**2+fy**2)``.
* Scales: ``s_j = 2**j * s0``, ``j = 1..J``.
* Window: smooth bump supported on ``[1/b, b]`` in the variable
  ``z = (2 s |xi| - (1/b + b)) / (b - 1/b)``.
  ``window(z) = exp(-1/(1 - z**2))`` inside, zero outside.
* Normalisation: each ``psi_s`` is ortho‑normalised so that its discrete
  ``L2`` norm equals 1 (scale independent).  This uses the Hermitian‐symmetry
  multiplicity weighting: DC and Nyquist bins counted once, others twice.
* ``psi_hat`` lives on the rfft half‑grid, shape ``(J, H, W//2+1)``, dtype real.

All functions are pure; gradients flow through ``wavelet_coeffs``.

"""

from __future__ import annotations

import math
from dataclasses import dataclass

import torch

__all__ = [
    "WaveletBank",
    "build_wavelet_bank",
    "wavelet_coeffs",
    "wavelet_magnitudes",
]


@dataclass
class WaveletBank:
    """A collection of radial wavelets with scale‑independent L2 normalisation.

    Attributes
    ----------
    scales:
        ``(J,)`` tuple of scale values ``s_j = 2**j * s0``, ``j = 1..J``.
    psi_hat:
        ``(J, H, W//2+1)`` real tensor of the Fourier transforms of the wavelets,
        already L2‑normalised (``||psi_s||_2 = 1`` for every scale).
    J, b, s0:
        Number of scales, bump support parameter, and base scale.
    """

    scales: tuple
    psi_hat: torch.Tensor
    J: int
    b: float
    s0: float

    def to(self, device):
        """Return a copy of this bank on *device* (dtype unchanged)."""
        return WaveletBank(
            self.scales,
            self.psi_hat.to(device),
            self.J,
            self.b,
            self.s0,
        )


def _window_annulus(
    xi: torch.Tensor, s: float, b: float
) -> torch.Tensor:
    """Smooth Meyer‑like bump supported where ``1/b <= s|xi| <= b``.

    The window depends only on the auxiliary variable

        z = (2 s |xi| - (1/b + b)) / (b - 1/b),

    which maps the annulus onto ``[-1, 1]``.  Inside ``|z|<1`` the function is

        ``window(z) = exp(-1/(1 - z**2))``;  outside it is zero.

    Parameters
    ----------
    xi:
        Magnitude (or full grid) of the radial frequency in rad/pixel,
        shape compatible with broadcasting against ``s``.
    s:
        Scale factor.
    b:
        Bump support parameter (``b > 1``, default 2).

    Returns
    -------
    ``(H, W//2+1)`` real tensor, ones on the annulus, zeros outside.
    """
    if b <= 1.0:
        raise ValueError(f"bump parameter b must be > 1, got {b}")
    z = (2.0 * s * xi - (1.0 / b + b)) / (b - 1.0 / b)
    inside = z.abs() < 1.0
    # denom = 1 - z**2, safe for |z| < 1
    denom = (1.0 - z**2).clamp_min(1e-30)
    win = torch.exp(-1.0 / denom)
    # outside the annulus => zero
    win = win * inside
    return win


def build_wavelet_bank(
    h: int,
    w: int,
    b: float = 2.0,
    s0: float = 0.25,
    J: int = 4,
    device: torch.device | str | None = None,
    dtype: torch.dtype = torch.float32,
) -> WaveletBank:
    """Build a :class:`WaveletBank` of radial Meyer‑like wavelets.

    The frequency grid uses the ``rfft`` half‑axis, so ``psi_hat`` has shape
    ``(J, H, W//2+1)``.  Each scale ``s_j = 2**j * s0`` has a discrete
  ``L2`` norm of exactly 1 (by the normalisation constant below).

    Parameters
    ----------
    h, w:
        Spatial image dimensions.
    b:
        Bump support parameter; the annulus for scale ``s`` is
        ``[1/(b*s), b/s]`` in frequency magnitude.
    s0:
        Base scale; the first scale is ``s_1 = 2 * s0``.
    J:
        Number of scales; scales are ``s_j = 2**j * s0``, ``j = 1..J``.

    Returns
    -------
    ``WaveletBank`` with ``psi_hat`` shape ``(J, H, W//2+1)``.
    """
    if h <= 0 or w <= 0:
        raise ValueError(f"wavelet bank dimensions must be positive, got h={h}, w={w}")
    # Frequency grid on the rfft half‑axis
    fy = torch.fft.fftfreq(h, d=1.0, device=device, dtype=dtype)
    fx = torch.fft.rfftfreq(w, d=1.0, device=device, dtype=dtype)
    yy, xx = torch.meshgrid(fy, fx, indexing="ij")
    xi = 2.0 * math.pi * torch.sqrt(yy * yy + xx * xx)  # (H, W//2+1)

    # Multiplicity weighting for the discrete Parseval / L2 norm:
    # DC (fx=0) and Nyquist (fx=W/2 even) are their own conjugate -> weight 1.
    # All other half‑grid bins appear in complex‑conjugate pairs -> weight 2.
    mult = torch.ones_like(xi, dtype=torch.float64)
    if w % 2 == 0:
        mult[:, -1] = 1.0  # Nyquist bin (already counted once)
    # DC at index 0 already weight 1; keep it.

    # Build each scale
    scales = []
    psi_hat_rows = []
    for j in range(1, J + 1):
        s = float(2.0 ** j * s0)
        scales.append(s)
        win = _window_annulus(xi, s, float(b))
        psi_hat_rows.append(win)

    # Stack scales along new dim 0 then normalise each scale to L2=1.
    # The discrete L2 norm under ortho unitary fft uses the mult weighting:
    #   ||psi_s||_2^2 = sum_{half grid} mult[k] * |psi_hat_s[k]|^2   (exactly unitary)
    psi_hat = torch.stack(psi_hat_rows, dim=0)  # (J, H, W//2+1)
    norms_sq = (mult.unsqueeze(0) * psi_hat ** 2).sum(dim=(1, 2))  # (J,)
    C = torch.sqrt(norms_sq).clamp_min(1e-30).reciprocal()  # (J,)
    psi_hat = psi_hat * C.reshape(-1, 1, 1)  # (J, H, W//2+1)  norms = 1

    # Pack into WaveletBank
    bankscales = tuple(float(sc) for sc in scales)
    return WaveletBank(
        scales=bankscales,
        psi_hat=psi_hat,
        J=J,
        b=float(b),
        s0=float(s0),
    )


def wavelet_coeffs(f: torch.Tensor, bank: WaveletBank) -> torch.Tensor:
    """Compute real wavelet coefficients ``W_s f``.

    Parameters
    ----------
    f:
        Input image ``(B, 1, H, W)``.
    bank:
        A :class:`WaveletBank` whose ``psi_hat`` matches ``f``'s spatial size.

    Returns
    -------
    ``(B, J, H, W)`` real tensor of wavelet coefficients (irfft2 of
    ``rfft2(f) * psi_hat``).
    """
    f = torch.as_tensor(f)
    if f.dim() != 4 or f.shape[1] != 1:
        raise ValueError(f"wavelet_coeffs expects (B,1,H,W), got {tuple(f.shape)}")
    if not isinstance(bank, WaveletBank):
        raise TypeError("bank must be a WaveletBank instance")
    H, W = f.shape[-2:]
    if bank.psi_hat.shape[1:] != (H, W // 2 + 1):
        raise ValueError(
            f"bank psi_hat shape {bank.psi_hat.shape[1:]} does not match "
            f"f rfft grid {(H, W//2+1)}"
        )
    F = torch.fft.rfft2(f, norm="ortho")  # (B, 1, H, W//2+1)
    P = bank.psi_hat.to(device=f.device, dtype=f.dtype).unsqueeze(0)  # (1, J, H, W//2+1)
    C = torch.fft.irfft2(F * P, s=(H, W), norm="ortho")  # (B, J, H, W)
    return C.real


def wavelet_magnitudes(f: torch.Tensor, bank: WaveletBank) -> torch.Tensor:
    """Return ``abs`` of the wavelet coefficients.

    Parameters
    ----------
    f:
        Input image ``(B, 1, H, W)``.
    bank:
        Matching :class:`WaveletBank`.

    Returns
    -------
    ``(B, J, H, W)`` real tensor.
    """
    return wavelet_coeffs(f, bank).abs()
