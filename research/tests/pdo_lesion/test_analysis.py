"""Tests for analyses A-F (brief section 4)."""
from __future__ import annotations

import torch
from torch.utils.data import DataLoader

from pdo_lesion.analysis import (
    intervention_analysis,
    leakage_probe,
    aggregation_test,
    gain_statistics,
    coherence_test,
    decomposition_table,
)
from pdo_lesion.data.synthetic import SyntheticDataset, collate_synthetic
from pdo_lesion.models import M0, M1, M4
from pdo_lesion.train import train_one_epoch
from pdo_lesion.utils.config import DataConfig, TrainConfig


def _setup():
    torch.manual_seed(0)
    cfg = DataConfig(image_size=64, train_size=48, val_size=24, test_size=24, ood_size=24,
                     lesion_prob=0.8, max_lesions=2, distractor_prob=0.8,
                     cache_dir=".cache/pdo_lesion_test")
    tr = DataLoader(SyntheticDataset(cfg, "train", 0), batch_size=16, collate_fn=collate_synthetic)
    va = DataLoader(SyntheticDataset(cfg, "val", 0), batch_size=16, collate_fn=collate_synthetic)
    te = DataLoader(SyntheticDataset(cfg, "test", 0), batch_size=16, collate_fn=collate_synthetic)
    m = M0(kappa=1.0, sigma=0.5, width=8, depth=2)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3)
    tcfg = TrainConfig()
    train_one_epoch(m, tr, opt, None, torch.device("cpu"), tcfg, 1)
    return m, {"M0": m, "M1": M1(), "M4": M4(width=8, depth=2)}, tr, va, te


def test_intervention_analysis_runs():
    m, _, _, _, te = _setup()
    r = intervention_analysis(m, te, torch.device("cpu"), max_batches=2)
    assert "baseline" in r and "interventions" in r
    for k in ("kill_gains", "spatial_mean", "swap_other_image", "spatial_shuffle", "rotate90", "zero_cnn_input"):
        assert k in r["interventions"]
        assert "auroc" in r["interventions"][k]


def test_aggregation_cancellation():
    m, _, _, _, te = _setup()
    r = aggregation_test(m, te, torch.device("cpu"), max_batches=2)
    assert r["cancellation_demo"]["linear_sum"] == 0.0
    assert r["cancellation_demo"]["lp"] > 0


def test_gain_statistics_runs():
    m, _, _, _, te = _setup()
    r = gain_statistics(m, te, torch.device("cpu"), max_batches=2)
    assert len(r["bands"]) > 0
    assert "hist_values" in r["bands"][0]


def test_coherence_test_runs():
    _, models, _, _, te = _setup()
    r = coherence_test(models, te, torch.device("cpu"), max_batches=2)
    assert set(r.keys()) == {"M0", "M1", "M4"}


def test_decomposition_table_runs():
    _, models, _, _, te = _setup()
    r = decomposition_table(models, te, torch.device("cpu"), max_batches=2)
    assert "models" in r
    for k in ("M0", "M1", "M4"):
        assert "overall" in r["models"][k]


def test_leakage_probe_runs():
    m, _, tr, va, te = _setup()
    r = leakage_probe(m, tr, va, te, torch.device("cpu"), max_batches=2)
    assert 0.0 <= r["probe_test_auroc"] <= 1.0
    assert "probe_matches_m0" in r
