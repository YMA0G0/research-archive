"""Unit tests for ops/gains.py – positive gains, Gaussian blur, per-band
rho, context normalisation.

All functions are pure; shapes and basic numerical properties are tested.
"""

import torch

from pdo_lesion.ops.gains import (
    band_rhos,
    context_normalize,
    gaussian_blur,
    positive_gains,
)

# --- positive_gains ----------------------------------------------------------

def test_positive_gains_basic():
    """g = gamma + softplus(g0); every gain >= gamma."""
    g0 = torch.tensor([-2.0, 0.0, 2.0])
    g = positive_gains(g0, 0.5)
    assert torch.all(g >= 0.5 - 1e-30)  # softplus >= 0
    # known softplus values (beta=1, threshold=20)
    expected_g = torch.tensor([0.626928, 1.193147, 2.626928])
    assert torch.allclose(g, expected_g, atol=1e-6)


def test_positive_gains_gamma_zero():
    """gamma=0 still works; gains can be arbitrarily small."""
    g0 = torch.tensor([-5.0, -1.0, 0.0])
    g = positive_gains(g0, 0.0)
    assert torch.all(g >= 0.0)


# --- gaussian_blur -----------------------------------------------------------

def test_gaussian_blur_constant_preserved():
    """A constant image is preserved exactly (up to fp)."""
    x = torch.full((1, 3, 17, 19), 2.5)
    y = gaussian_blur(x, 2.0)
    assert torch.allclose(y, torch.full_like(x, 2.5), atol=1e-5)


def test_gaussian_blur_rho_zero_identity():
    """rho=0 returns the input unchanged."""
    x = torch.randn(2, 4, 32, 32)
    y = gaussian_blur(x, 0.0)
    assert torch.allclose(y, x, atol=1e-12)


def test_gaussian_blur_shape():
    """Output shape matches input."""
    x = torch.randn(2, 4, 32, 32)
    y = gaussian_blur(x, 1.0)
    assert y.shape == x.shape


# --- band_rhos ---------------------------------------------------------------

def test_band_rhos_adaptive():
    """rho_k = c * exp(-t_k); decreases with frequency."""
    centers = torch.tensor([0.25, 0.75, 1.25, 1.75])
    rhos = band_rhos(centers, 'adaptive', c=3.0)
    assert rhos.shape == (4,)
    # Should be strictly decreasing because exp(-t) decreases as t increases
    assert torch.all(rhos[1:] < rhos[:-1])


def test_band_rhos_fixed():
    """rho_k = fixed for all k."""
    centers = torch.tensor([0.25, 0.75, 1.25, 1.75])
    rhos = band_rhos(centers, 'fixed', fixed=2.0)
    assert torch.all(rhos == 2.0)


# --- context_normalize -------------------------------------------------------

def test_context_normalize_shape():
    """Output shape (B,K,H,W) matches input."""
    g = torch.randn(2, 3, 16, 16)
    gt = context_normalize(g, 0.5)
    assert gt.shape == g.shape


def test_context_normalize_rho_vector():
    """Per-band rho tensor works."""
    g = torch.randn(1, 2, 9, 9)
    gt = context_normalize(g, torch.tensor([0.1, 0.2]))
    assert gt.shape == g.shape


def test_context_normalize_eps_stability():
    """Small eps does not cause blow-up."""
    g = torch.randn(1, 2, 9, 9) + 0.1  # keep gains positive-ish
    gt = context_normalize(g, 0.5, eps=1e-6)
    assert gt.shape == g.shape


# ---------------------------------------------------------------------------
# End of test_ops_gains
# ---------------------------------------------------------------------------
