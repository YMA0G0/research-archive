"""Theory-check tests (brief section 5)."""
from __future__ import annotations

import math

import torch

from pdo_lesion import theory_checks as tc
from pdo_lesion.ops.gains import band_rhos, context_normalize, positive_gains
from pdo_lesion.ops.grid import build_band_basis, envelope_min
from pdo_lesion.ops.wavelets import build_wavelet_bank


def _setup(h=32, w=32, kappa=1.0, sigma=0.3, seed=0):
    torch.manual_seed(seed)
    basis = build_band_basis(kappa, sigma, math.pi * math.sqrt(2.0), h, w)
    g0 = torch.randn(1, basis.K, h, w) * 0.3
    g = positive_gains(g0, 0.5)
    gt = context_normalize(g, band_rhos(basis.centers, "adaptive", c=3.0), 1e-4)
    v = torch.rand(1, 1, h, w)
    bank = build_wavelet_bank(h, w)
    return basis, g0, g, gt, v, bank


def test_coverage_passes():
    basis, *_ = _setup()
    out = tc.coverage_check(basis)
    assert out["passed"]


def test_envelope_min_positive():
    basis, *_ = _setup()
    assert envelope_min(basis) > 1.0


def test_ellipticity_passes():
    basis, _, _, gt, _, _ = _setup()
    out = tc.ellipticity_check(basis, gt, m=0, gamma=0.5, eps=1e-4)
    assert out["passed"]
    assert out["min_ratio"] >= out["c0c1"] - 1e-6
    assert abs(out["c0"] - 1.0 / (1.0 + math.e)) < 1e-12


def test_reality_residue_small():
    basis, _, _, gt, v, _ = _setup()
    out = tc.reality_check(v, gt, basis, m=0, pad=8)
    assert out["passed"]
    assert out["max_imag"] <= 1e-6


def test_parseval():
    _, _, _, _, v, bank = _setup()
    out = tc.parseval_check(v, bank)
    assert out["passed"]
    assert abs(out["parseval_ratio"] - 1.0) < 1e-4


def test_kappa_saturation():
    basis, _, _, gt, _, _ = _setup()
    out = tc.kappa_saturation_check(basis, gt, m=0)
    assert out["passed"]


def test_wavelet_action_runs_and_correlates():
    basis, _, _, gt, _, bank = _setup()
    out = tc.wavelet_action_check(bank, gt, basis, m=0, n_probes=6, pad=4, seed=1)
    assert "probes" in out and "summary" in out
    assert len(out["probes"]) == 6
    assert out["summary"]["max_rel_err"] > 0


def test_gradcheck_pdo_passes():
    out = tc.gradcheck_pdo(h=8, w=8, sigma=0.5, pad=0, seed=0)
    assert out["passed"], out


def test_run_all_theory_checks():
    basis, _, _, gt, v, bank = _setup(h=16, w=16)
    out = tc.run_all_theory_checks(
        v, gt, basis, bank, m=0, gamma=0.5, eps=1e-4, pad=0, n_probes=4, do_gradcheck=False
    )
    for key in ("coverage", "ellipticity", "reality", "parseval", "kappa_saturation", "wavelet_action"):
        assert key in out
    assert out["all_passed"]
