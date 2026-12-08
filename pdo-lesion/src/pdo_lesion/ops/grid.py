"""Radial frequency grids, log-frequency coordinates and band profiles.

Conventions (brief section 0, contracts ``ops/grid.py``)
--------------------------------------------------------
Frequencies are in **rad/pixel**: ``xi = 2*pi*f`` with ``f`` in cycles/pixel.
For a real ``(H, W)`` signal the radial magnitude ranges over
``[0, pi*sqrt(2)]`` (the corner of the full FFT frequency grid).

We use the Kohn-Nirenberg-type weight

    <xi>_kappa = sqrt(kappa**2 + |xi|**2),   t = log <xi>_kappa,   t0 = log kappa.

Band profiles::

    Phi_k(t) = exp(-(t - t_k)**2 / (2 sigma**2))     for 1 <= k < K,
    Phi_K(t) = 1 / (1 + exp(-(t - t_K) / sigma))     terminal sigmoid.

Centres are built as ``t_1 = t0 + sigma/2``, ``t_{k+1} = t_k + sigma`` with
``K`` the smallest integer such that ``t_K >= log sqrt(kappa**2 + max_freq**2)``.
That choice is exactly the coverage condition checked by :func:`assert_coverage`
(``t_1 <= t0 + sigma``, spacing ``<= sigma``, ``t_K >= tmax``).

All functions are pure and differentiable (except the explicit assertions);
no global state is used.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import torch

__all__ = [
    "BandBasis",
    "radial_frequency_grid",
    "log_freq",
    "band_centers",
    "band_profiles",
    "build_band_basis",
    "symbol_h",
    "assert_coverage",
    "envelope_min",
]

_TWO_PI = 2.0 * math.pi


@dataclass
class BandBasis:
    """Radial band basis on a ``(H, W)`` full FFT frequency grid.

    Attributes
    ----------
    kappa, sigma:
        Log-frequency smoothing parameters (``sigma > 0``).
    centers:
        ``(K,)`` band centres ``t_k`` (increasing).
    t0, tmax:
        ``log kappa`` and ``log sqrt(kappa**2 + max_freq**2)``.
    xi:
        ``(H, W)`` radial frequency magnitude in rad/pixel.
    t:
        ``(H, W)`` log-frequency coordinate ``log <xi>_kappa``.
    phi:
        ``(K, H, W)`` band profiles ``Phi_k(t(xi))``.
    envelope:
        ``(H, W)`` radial envelope ``sum_k phi_k``.
    K:
        Number of bands.
    """

    kappa: float
    sigma: float
    centers: torch.Tensor
    t0: float
    tmax: float
    xi: torch.Tensor
    t: torch.Tensor
    phi: torch.Tensor
    envelope: torch.Tensor
    K: int


def radial_frequency_grid(
    h: int, w: int, device: torch.device | str | None = None, dtype: torch.dtype = torch.float32
) -> torch.Tensor:
    """Return the ``(H, W)`` radial frequency magnitude in rad/pixel.

    Uses the *full* FFT frequency grid (``torch.fft.fftfreq`` on both axes), so
    ``xi`` has shape ``(H, W)`` and ``max(xi) = pi*sqrt(2)`` for even ``H=W``.

    Shapes: ``(H, W) -> (H, W)``.
    """
    if h <= 0 or w <= 0:
        raise ValueError(f"grid dimensions must be positive, got h={h}, w={w}")
    fy = torch.fft.fftfreq(h, d=1.0, device=device, dtype=dtype)
    fx = torch.fft.fftfreq(w, d=1.0, device=device, dtype=dtype)
    yy, xx = torch.meshgrid(fy, fx, indexing="ij")
    return _TWO_PI * torch.sqrt(yy * yy + xx * xx)


def log_freq(xi: torch.Tensor, kappa: float) -> torch.Tensor:
    """Return ``t = log sqrt(kappa**2 + |xi|**2)`` (elementwise).

    Shapes: ``xi (...,) -> (...,)``.  Requires ``kappa > 0``.
    """
    if kappa <= 0.0:
        raise ValueError(f"kappa must be positive, got {kappa}")
    xi = torch.as_tensor(xi)
    if not torch.is_floating_point(xi):
        xi = xi.to(torch.float32)
    return torch.log(torch.sqrt(float(kappa) * float(kappa) + xi * xi))


def band_centers(kappa: float, sigma: float, max_freq: float) -> torch.Tensor:
    """Return the increasing band centres ``t_k`` as a float64 ``(K,)`` tensor.

    ``t_1 = t0 + sigma/2`` and ``t_{k+1} - t_k = sigma``.  ``K`` is the minimal
    integer with ``t_K >= log sqrt(kappa**2 + max_freq**2)``.
    """
    if kappa <= 0.0 or sigma <= 0.0 or max_freq <= 0.0:
        raise ValueError(
            f"kappa, sigma and max_freq must be positive, got "
            f"kappa={kappa}, sigma={sigma}, max_freq={max_freq}"
        )
    t0 = math.log(kappa)
    tmax = math.log(math.sqrt(kappa * kappa + max_freq * max_freq))
    t1 = t0 + 0.5 * sigma
    k = max(1, int(math.ceil((tmax - t1) / sigma)))
    # Guard against floating-point round-off in the ceil above and enforce the
    # minimal-K contract exactly.
    while k > 1 and t1 + (k - 2) * sigma >= tmax:
        k -= 1
    while t1 + (k - 1) * sigma < tmax:
        k += 1
    return t1 + sigma * torch.arange(k, dtype=torch.float64)


def band_profiles(t: torch.Tensor, centers: torch.Tensor, sigma: float) -> torch.Tensor:
    """Evaluate the band profiles on a log-frequency map.

    ``Phi_k(t) = exp(-(t - t_k)^2 / (2 sigma^2))`` for ``k < K-1`` and the
    terminal sigmoid ``Phi_K(t) = 1/(1 + exp(-(t - t_K)/sigma))``.

    Shapes: ``t (...,)``, ``centers (K,) -> (K, ...)``.  The output follows the
    dtype/device of ``t``; ``centers`` are cast to it.
    """
    if sigma <= 0.0:
        raise ValueError(f"sigma must be positive, got {sigma}")
    t = torch.as_tensor(t)
    if not torch.is_floating_point(t):
        t = t.to(torch.float32)
    centers = torch.as_tensor(centers, dtype=t.dtype, device=t.device).reshape(-1)
    k_bands = int(centers.numel())
    if k_bands == 0:
        raise ValueError("centers must contain at least one band centre")
    gauss = torch.exp(-((t.unsqueeze(0) - centers.reshape(k_bands, *([1] * t.ndim))) ** 2) /
                      (2.0 * float(sigma) ** 2))
    terminal = torch.sigmoid((t - centers[-1]) / float(sigma)).unsqueeze(0)
    if k_bands == 1:
        return terminal
    return torch.cat([gauss[: k_bands - 1], terminal], dim=0)


def build_band_basis(
    kappa: float,
    sigma: float,
    max_freq: float,
    h: int,
    w: int,
    device: torch.device | str | None = None,
    dtype: torch.dtype = torch.float32,
) -> BandBasis:
    """Build a :class:`BandBasis` on the ``(H, W)`` full frequency grid.

    The coverage assertion :func:`assert_coverage` is run before returning, so
    a successfully built basis always satisfies the coverage contract.
    """
    centers = band_centers(kappa, sigma, max_freq).to(device=device, dtype=dtype)
    xi = radial_frequency_grid(h, w, device=device, dtype=dtype)
    t = log_freq(xi, kappa)
    phi = band_profiles(t, centers, sigma)
    envelope = phi.sum(dim=0)
    basis = BandBasis(
        kappa=float(kappa),
        sigma=float(sigma),
        centers=centers,
        t0=float(math.log(kappa)),
        tmax=float(math.log(math.sqrt(kappa * kappa + max_freq * max_freq))),
        xi=xi,
        t=t,
        phi=phi,
        envelope=envelope,
        K=int(centers.numel()),
    )
    assert_coverage(basis)
    return basis


def symbol_h(
    kappa: float,
    sigma: float,
    centers: torch.Tensor,
    m: int,
    h: int,
    w: int,
    device: torch.device | str | None = None,
    dtype: torch.dtype = torch.float32,
) -> torch.Tensor:
    """Return the per-band symbols ``h_k = <xi>_kappa^m * phi_k(t)``.

    Shapes: ``centers (K,)`` -> ``(K, H, W)`` on the full FFT frequency grid.
    """
    if int(m) != m or m < 0:
        raise ValueError(f"m must be a non-negative integer, got {m}")
    centers = torch.as_tensor(centers)
    xi = radial_frequency_grid(h, w, device=device, dtype=dtype)
    t = log_freq(xi, kappa)
    phi = band_profiles(t, centers, sigma)
    kxi = torch.sqrt(float(kappa) * float(kappa) + xi * xi)
    weight = kxi.pow(int(m)) if m > 0 else torch.ones_like(kxi)
    return weight.unsqueeze(0) * phi


def assert_coverage(basis: BandBasis) -> None:
    """Raise ``AssertionError`` unless the band-centre coverage holds.

    Conditions: ``t_1 <= t0 + sigma``, ``max_k (t_{k+1}-t_k) <= sigma`` (with
    positive, increasing centres), and ``t_K >= tmax``.  A tolerance of
    ``1e-5`` absorbs float32 rounding of the stored centres.
    """
    tol = 1e-5
    centers = torch.as_tensor(basis.centers, dtype=torch.float64).reshape(-1)
    if centers.numel() == 0:
        raise AssertionError("band basis has no centres")
    if centers.numel() > 1:
        spacings = torch.diff(centers)
        if bool((spacings <= 0.0).any()):
            raise AssertionError(f"band centres are not strictly increasing: {centers}")
        max_spacing = float(spacings.max())
    else:
        max_spacing = 0.0
    t1 = float(centers[0])
    tk = float(centers[-1])
    if not t1 <= basis.t0 + basis.sigma + tol:
        raise AssertionError(
            f"first centre too far from t0: t1-t0={t1 - basis.t0:.6g} "
            f"> sigma={basis.sigma:.6g}"
        )
    if max_spacing > basis.sigma + tol:
        raise AssertionError(f"band spacing {max_spacing:.6g} exceeds sigma={basis.sigma:.6g}")
    if tk < basis.tmax - tol:
        raise AssertionError(
            f"last centre below tmax: tK={tk:.6g} < tmax={basis.tmax:.6g}"
        )


def envelope_min(basis: BandBasis) -> float:
    """Return ``min_{x,xi} sum_k phi_k(t(xi))`` (scalar float)."""
    return float(torch.as_tensor(basis.envelope).min())
