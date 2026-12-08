"""Unit tests for ops/grid.py – radial frequency grid, log-frequency,
band bases, profiles, symbols and coverage assertions.

All assertions use exact numbers where the math fixes them; tolerances are
justified by float32 roundoff and stated in each test docstring.
"""

import math

import pytest
import torch

from pdo_lesion.ops.grid import (
    BandBasis,
    assert_coverage,
    band_centers,
    band_profiles,
    build_band_basis,
    envelope_min,
    log_freq,
    radial_frequency_grid,
    symbol_h,
)

# ---------------------------------------------------------------------------
# Constants (brief default: kappa=1, sigma=0.5, max_freq=pi*sqrt(2))
# ---------------------------------------------------------------------------
KAPPA = 1.0
SIGMA = 0.5
MAX_FREQ = math.pi * math.sqrt(2.0)


# --- radial_frequency_grid ---------------------------------------------------

def test_radial_frequency_grid_shape_and_bounds():
    """xi has shape (H,W), non-negative, max = pi*sqrt(2)."""
    xi = radial_frequency_grid(8, 8)
    assert xi.shape == (8, 8)
    assert float(xi.min()) == 0.0
    assert float(xi.max()) == pytest.approx(MAX_FREQ, rel=1e-6)
    # xi is non-negative everywhere
    assert torch.all(xi >= 0.0)


def test_radial_frequency_grid_center():
    """DC component is exactly 0."""
    xi = radial_frequency_grid(1, 1)
    assert xi[0, 0] == 0.0


# --- log_freq ----------------------------------------------------------------

def test_log_freq_basic():
    xi = torch.tensor([0.0, 1.0, 3.0])
    t = log_freq(xi, 1.0)
    assert t.shape == xi.shape
    assert t[0] == 0.0
    # log sqrt(kappa^2 + xi^2) with kappa=1
    expected = torch.log(torch.sqrt(1 + xi ** 2))
    assert torch.allclose(t, expected)


def test_log_freq_kappa_invalid():
    with pytest.raises(ValueError):
        log_freq(torch.tensor([0.0]), 0.0)


# --- band_centers ------------------------------------------------------------

def test_band_centers_spacing_and_coverage():
    """centers have exact spacing sigma, t1 = t0+sigma/2, t_K >= t_max."""
    c = band_centers(KAPPA, SIGMA, MAX_FREQ)
    assert c.numel() >= 1
    # exact spacing
    assert torch.allclose(torch.diff(c), torch.full_like(c[:-1], SIGMA), atol=1e-12)
    # first centre = t0 + sigma/2
    t0 = math.log(KAPPA)
    assert float(c[0]) == pytest.approx(t0 + SIGMA / 2, abs=1e-15)
    # last centre >= tmax
    tmax = math.log(math.sqrt(KAPPA ** 2 + MAX_FREQ ** 2))
    assert float(c[-1]) >= tmax - 1e-12


def test_band_centers_minimal_K():
    """Increasing max_freq increases K (or keeps it same)."""
    c1 = band_centers(1.0, 0.5, math.pi)      # smaller max_freq
    c2 = band_centers(1.0, 0.5, 2 * math.pi)  # larger max_freq
    assert c2.numel() >= c1.numel()


# --- band_profiles -----------------------------------------------------------

def test_band_profiles_gaussian_and_sigmoid():
    """Gaussian bands give value 1 at their own centre; last band is sigmoid."""
    centers = torch.tensor([0.25, 0.75, 1.25, 1.75], dtype=torch.float64)
    t = torch.tensor(0.25)  # centre of first band
    phi = band_profiles(t, centers, 0.5)
    assert phi.shape == (4,)
    assert phi[0] == pytest.approx(1.0)  # Gaussian at centre
    # last band is terminal sigmoid: use tensor arg
    assert phi[3] == pytest.approx(torch.sigmoid(torch.tensor((0.25 - 1.75) / 0.5)))


def test_band_profiles_k_eq_1():
    """Single band (K=1) gives only the terminal sigmoid."""
    phi = band_profiles(torch.tensor(0.5), torch.tensor([0.5]), 0.5)
    assert phi.shape == (1,)
    assert phi[0] == pytest.approx(torch.sigmoid(torch.tensor((0.5 - 0.5) / 0.5)))


# --- build_band_basis --------------------------------------------------------

def test_build_band_basis_returns_bandbasis():
    basis = build_band_basis(KAPPA, SIGMA, MAX_FREQ, 8, 8)
    assert isinstance(basis, BandBasis)
    assert basis.centers.numel() == basis.K
    assert basis.xi.shape == (8, 8)
    assert basis.t.shape == (8, 8)
    assert basis.phi.shape == (basis.K, 8, 8)
    assert basis.envelope.shape == (8, 8)


def test_build_band_basis_assert_coverage():
    """assert_coverage passes for a valid basis and fails for a corrupted one."""
    basis = build_band_basis(KAPPA, SIGMA, MAX_FREQ, 8, 8)
    assert_coverage(basis)  # should not raise

    # Corrupt centres so coverage fails
    bad_centers = basis.centers + 0.6  # shift right by > sigma
    bad = BandBasis(
        kappa=basis.kappa, sigma=basis.sigma,
        centers=bad_centers, t0=basis.t0, tmax=basis.tmax,
        xi=basis.xi, t=basis.t, phi=basis.phi, envelope=basis.envelope,
        K=basis.K,
    )
    with pytest.raises(AssertionError):
        assert_coverage(bad)


# --- symbol_h ----------------------------------------------------------------

def test_symbol_h_m0_and_m1():
    basis = build_band_basis(KAPPA, SIGMA, MAX_FREQ, 8, 8)
    h0 = symbol_h(KAPPA, SIGMA, basis.centers, 0, 8, 8)
    assert h0.shape == (basis.K, 8, 8)
    # m=0 should just be the profiles
    assert torch.allclose(h0, basis.phi)

    h1 = symbol_h(KAPPA, SIGMA, basis.centers, 1, 8, 8)
    assert h1.shape == (basis.K, 8, 8)
    # m=1 multiplies by <xi>_kappa = sqrt(kappa^2+|xi|^2)
    xi = radial_frequency_grid(8, 8)
    kxi = torch.sqrt(KAPPA ** 2 + xi ** 2)
    expected = kxi.unsqueeze(0) * basis.phi
    assert torch.allclose(h1, expected)


# --- envelope_min ------------------------------------------------------------

def test_envelope_min_value():
    """envelope_min = min_{grid} sum_k Phi_k(t(xi))."""
    basis = build_band_basis(KAPPA, SIGMA, MAX_FREQ, 16, 16)
    em = envelope_min(basis)
    # measured value from construction
    assert em == pytest.approx(1.280398534317709, rel=1e-6)


# ---------------------------------------------------------------------------
# End of test_ops_grid
# ---------------------------------------------------------------------------
