"""Positive gain maps and context normalisation.

Conventions (contracts ``ops/gains.py``)
---------------------------------------
* Raw head output ``g0``: ``(B, K, H, W)``.
* Positive gains: ``g = gamma + softplus(g0)`` → ``(B, K, H, W)``.
* Context normalisation: ``gt_k(x) = g_k(x) / (eps + (G_rho_k * g_k)(x))`` where
  ``G_rho`` is a normalised separable Gaussian applied with reflect padding.
* Adaptive per-band bandwidth: ``rho_k = c * exp(-t_k)``; fixed mode uses a
  shared ``rho``.

No global state; all functions are differentiable w.r.t. their tensor inputs.
"""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F

__all__ = [
    "gaussian_blur",
    "positive_gains",
    "band_rhos",
    "context_normalize",
]


def _kernel_1d(rho: float, dtype: torch.dtype, device: torch.device) -> tuple[torch.Tensor, int]:
    """Normalised 1-D Gaussian kernel with radius ``ceil(3*rho)``."""
    radius = max(1, int(math.ceil(3.0 * rho)))
    x = torch.arange(-radius, radius + 1, dtype=dtype, device=device)
    k = torch.exp(-0.5 * (x / float(rho)) ** 2)
    return k / k.sum(), radius


def gaussian_blur(
    x: torch.Tensor, rho: float, padding: str = "reflect"
) -> torch.Tensor:
    """Separable normalised Gaussian blur of a ``(B, C, H, W)`` tensor.

    The kernel has radius ``ceil(3*rho)`` and unit sum, so constants are
    preserved.  Reflect padding is used when possible; if the requested radius
    does not fit inside the spatial extent (``rho`` large relative to ``H`` or
    ``W``) the radius is clamped to ``min(H-1, W-1)`` so the operation stays
    well defined.  ``rho <= 0`` is the identity.

    Shapes: ``(B, C, H, W) -> (B, C, H, W)``.
    """
    x = torch.as_tensor(x)
    if x.dim() != 4:
        raise ValueError(f"gaussian_blur expects (B,C,H,W), got shape {tuple(x.shape)}")
    if rho <= 0.0:
        return x
    b, c, h, w = x.shape
    radius = min(max(1, int(math.ceil(3.0 * rho))), h - 1, w - 1)
    if radius < 1:
        return x
    kernel, radius = _kernel_1d(rho, x.dtype, x.device)
    L = 2 * radius + 1
    kernel = kernel[:L]
    kh = kernel.view(1, 1, 1, L).repeat(c, 1, 1, 1)  # (C,1,1,L)
    kv = kernel.view(1, 1, L, 1).repeat(c, 1, 1, 1)  # (C,1,L,1)
    xp = F.pad(x, (radius, radius, radius, radius), mode=padding)
    tmp = F.conv2d(xp, kh, groups=c)
    return F.conv2d(tmp, kv, groups=c)


def positive_gains(g0: torch.Tensor, gamma: float) -> torch.Tensor:
    """Return ``g = gamma + softplus(g0)``.

    Shapes: ``(B, K, H, W) -> (B, K, H, W)``.  Since ``softplus >= 0``, every
    gain satisfies ``g >= gamma``.
    """
    if gamma < 0.0:
        raise ValueError(f"gamma must be non-negative, got {gamma}")
    return float(gamma) + F.softplus(torch.as_tensor(g0))


def band_rhos(
    centers: torch.Tensor, mode: str, c: float = 3.0, fixed: float = 3.0
) -> torch.Tensor:
    """Return per-band Gaussian bandwidths ``rho_k`` as a ``(K,)`` tensor.

    ``mode='adaptive'``: ``rho_k = c * exp(-t_k)`` (high-frequency bands get a
    narrower context kernel).  ``mode='fixed'``: ``rho_k = fixed`` for all ``k``.
    """
    centers = torch.as_tensor(centers, dtype=torch.float64).reshape(-1)
    if centers.numel() == 0:
        raise ValueError("centers must be non-empty")
    if mode == "adaptive":
        if c <= 0.0:
            raise ValueError(f"c must be positive in adaptive mode, got {c}")
        return float(c) * torch.exp(-centers)
    if mode == "fixed":
        if fixed <= 0.0:
            raise ValueError(f"fixed rho must be positive, got {fixed}")
        return torch.full((centers.numel(),), float(fixed), dtype=centers.dtype)
    raise ValueError(f"unknown rho mode {mode!r}; expected 'adaptive' or 'fixed'")


def context_normalize(
    g: torch.Tensor, rho: torch.Tensor | float, eps: float = 1e-4
) -> torch.Tensor:
    """Context-normalise gains: ``gt_k = g_k / (eps + G_{rho_k} * g_k)``.

    Parameters
    ----------
    g:
        ``(B, K, H, W)`` positive gains.
    rho:
        Scalar bandwidth or ``(K,)`` per-band bandwidths (see
        :func:`band_rhos`).
    eps:
        Stabiliser in the denominator (default ``1e-4``).

    Shapes: ``(B, K, H, W) -> (B, K, H, W)``.
    """
    g = torch.as_tensor(g)
    if g.dim() != 4:
        raise ValueError(f"context_normalize expects (B,K,H,W), got shape {tuple(g.shape)}")
    if eps <= 0.0:
        raise ValueError(f"eps must be positive, got {eps}")
    b, k_bands, h, w = g.shape
    if torch.is_tensor(rho):
        r = rho.to(device=g.device, dtype=g.dtype).reshape(-1)
        if r.numel() == 1:
            rhos = [float(r[0])] * k_bands
        elif r.numel() == k_bands:
            rhos = [float(v) for v in r]
        else:
            raise ValueError(
                f"rho tensor must have 1 or K={k_bands} entries, got {r.numel()}"
            )
    else:
        rhos = [float(rho)] * k_bands
    if any(r <= 0.0 for r in rhos):
        raise ValueError(f"all rho values must be positive, got {rhos}")
    bands = []
    for k in range(k_bands):
        gk = g[:, k : k + 1]
        denom = float(eps) + gaussian_blur(gk, rhos[k])
        bands.append(gk / denom)
    return torch.cat(bands, dim=1)
