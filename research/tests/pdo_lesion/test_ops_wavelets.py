"""Unit tests for ops/wavelets.py – Meyer‑like wavelet bank, coefficient
computation and magnitude.

All functions are pure; shapes, reality of coefficients, and basic properties
are verified.  The wavelet bank normalises each psi_s so that its discrete
L2 norm (via the Hermitian‑symmetry multiplicity weighting used in Parseval)
is scale‑independent; coefficients are real.
"""


import torch

from pdo_lesion.ops.wavelets import (
    build_wavelet_bank,
    wavelet_coeffs,
    wavelet_magnitudes,
)

# --- build_wavelet_bank ------------------------------------------------------

def test_wavelet_bank_scales():
    """Scales are s_j = 2**j * s0 for j=1..J."""
    bank = build_wavelet_bank(16, 16, b=2.0, s0=0.25, J=4)
    expected = (0.5, 1.0, 2.0, 4.0)
    assert bank.scales == expected


def test_wavelet_bank_psi_hat_shape():
    """psi_hat has shape (J, H, W//2+1)."""
    bank = build_wavelet_bank(16, 16, b=2.0, s0=0.25, J=4)
    assert bank.psi_hat.shape == (4, 16, 9)  # 16//2+1 = 9


def test_wavelet_bank_psi_hat_real():
    """psi_hat is real (not complex)."""
    bank = build_wavelet_bank(16, 16)
    assert bank.psi_hat.dtype.is_floating_point
    assert not torch.is_complex(bank.psi_hat)


def test_wavelet_bank_to_device():
    """Moving bank to a device works."""
    bank = build_wavelet_bank(16, 16)
    bank2 = bank.to('cpu')
    assert bank2.psi_hat.device.type == 'cpu'


def test_wavelet_bank_bandpass_constant():
    """A constant image should yield near‑zero wavelet coefficients because
    the wavelet window has support 1/b <= s|xi| <= b, excluding |xi|=0."""
    bank = build_wavelet_bank(16, 16)
    f = torch.ones(1, 1, 16, 16)
    c = wavelet_coeffs(f, bank)
    # coefficients should be very small (the window excludes DC)
    assert c.abs().max().item() < 1e-5


# --- wavelet_coeffs ----------------------------------------------------------

def test_wavelet_coeffs_shape():
    """wavelet_coeffs returns (B, J, H, W)."""
    bank = build_wavelet_bank(16, 16, b=2.0, s0=0.25, J=4)
    f = torch.ones(1, 1, 16, 16)
    c = wavelet_coeffs(f, bank)
    assert c.shape == (1, 4, 16, 16)


def test_wavelet_coeffs_real():
    """wavelet_coeffs returns real tensor."""
    bank = build_wavelet_bank(16, 16)
    f = torch.randn(2, 1, 16, 16)
    c = wavelet_coeffs(f, bank)
    assert c.dtype.is_floating_point
    assert not torch.is_complex(c)


def test_wavelet_coeffs_vs_magnitudes():
    """wavelet_magnitudes = abs(wavelet_coeffs)."""
    bank = build_wavelet_bank(16, 16)
    f = torch.randn(1, 1, 16, 16)
    c = wavelet_coeffs(f, bank)
    m = wavelet_magnitudes(f, bank)
    assert torch.allclose(m, c.abs())


# --- wavelet_magnitudes ------------------------------------------------------

def test_wavelet_magnitudes_shape():
    """wavelet_magnitudes returns (B, J, H, W)."""
    bank = build_wavelet_bank(16, 16)
    f = torch.ones(2, 1, 16, 16)
    m = wavelet_magnitudes(f, bank)
    assert m.shape == (2, 4, 16, 16)


# ---------------------------------------------------------------------------
# End of test_ops_wavelets
# ---------------------------------------------------------------------------
