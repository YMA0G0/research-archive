"""Model interface and ablation tests (brief section 2)."""
from __future__ import annotations

import pytest
import torch

from pdo_lesion.models import M0, M1, M2, M3, M4, M5, M6, build_model, capacity_preset


MODEL_CTORS = {
    "M0": lambda: M0(kappa=1.0, sigma=0.5, width=16, depth=3),
    "M1": lambda: M1(),
    "M2": lambda: M2(),
    "M3": lambda: M3(width=16, depth=3),
    "M4": lambda: M4(width=16, depth=3),
    "M5": lambda: M5(kappa=1.0, sigma=0.5, width=16, depth=3),
    "M6": lambda: M6(kappa=1.0, sigma=0.5, width=16, depth=3),
}


@pytest.mark.parametrize("name", list(MODEL_CTORS))
def test_forward_shape_and_intermediates(name):
    model = MODEL_CTORS[name]()
    x = torch.rand(2, 1, 64, 64)
    out = model(x)
    assert out.shape == (2, 1, 64, 64)
    out2, inter = model(x, return_intermediates=True)
    assert out2.shape == out.shape
    assert isinstance(inter, dict)
    assert len(inter) > 0


@pytest.mark.parametrize("name", list(MODEL_CTORS))
def test_gradient_flow(name):
    model = MODEL_CTORS[name]()
    x = torch.rand(2, 1, 64, 64)
    out = model(x)
    out.mean().backward()
    grads = [p.grad for p in model.parameters() if p.grad is not None]
    assert len(grads) > 0
    assert any(g.abs().sum() > 0 for g in grads)


def test_self_conditioning_and_distinct_q():
    model = M0(width=16, depth=3)
    x = torch.rand(2, 1, 64, 64)
    q = torch.rand(2, 1, 64, 64)
    assert model(x).shape == model(x, q=q).shape


def test_gt_override_changes_output():
    torch.manual_seed(0)
    model = M0(width=16, depth=3)
    x = torch.rand(2, 1, 64, 64)
    base = model(x)
    _, inter = model(x, return_intermediates=True)
    gt = inter["gt"]
    over = model(x, gt_override=torch.zeros_like(gt))
    assert not torch.allclose(base, over)


def test_build_model_exact_names():
    for name in ("M0", "M1", "M2", "M3", "M4", "M5", "M6"):
        m = build_model(name)
        assert m.model_name == name
    with pytest.raises(ValueError):
        build_model("M7")


def test_m4_parameter_matching_within_5pct():
    m0 = M0(width=24, depth=3)
    rec = M4.match_width(m0.parameter_count(), depth=m0.depth)
    assert rec["passed"], rec
    assert rec["rel_diff"] <= 0.05


def test_capacity_presets():
    assert capacity_preset("small")[0] < capacity_preset("large")[0]
    assert capacity_preset("medium")[1] >= capacity_preset("small")[1]


def test_m5_uses_signed_linear_sum():
    model = M5(width=16, depth=3)
    x = torch.rand(2, 1, 64, 64)
    _, it = model(x, return_intermediates=True)
    # aggregated map must be signed
    assert float(it["aggregated"].min()) < 0.0
