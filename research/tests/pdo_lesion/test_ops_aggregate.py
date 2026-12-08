"""Aggregation operator tests (brief section 0)."""
from __future__ import annotations

import torch

from pdo_lesion.ops.aggregate import aggregate


def test_lp_default():
    c = torch.tensor([[[[3.0, 4.0]]]])  # (1,1,1,2)
    out = aggregate(c, "lp", p=2.0)
    # one scale: |c| = 3,4
    assert torch.allclose(out, torch.tensor([[[[3.0, 4.0]]]]), atol=1e-5)


def test_lp_two_scales():
    c = torch.tensor([[[[3.0]], [[4.0]]]])  # (1,2,1,1)
    out = aggregate(c, "lp", p=2.0)
    assert abs(float(out) - 5.0) < 1e-5


def test_max():
    c = torch.tensor([[[[3.0]], [[-7.0]]]])
    out = aggregate(c, "max")
    assert abs(float(out) - 7.0) < 1e-6


def test_linear_sum_signed_cancellation():
    c = torch.tensor([[[[3.0]], [[-3.0]]]])
    out = aggregate(c, "linear_sum")
    assert abs(float(out)) < 1e-6


def test_invalid_mode():
    try:
        aggregate(torch.zeros(1, 2, 4, 4), "nope")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_output_shape():
    c = torch.randn(2, 4, 16, 16)
    for mode in ("lp", "max", "linear_sum"):
        assert aggregate(c, mode).shape == (2, 1, 16, 16)
