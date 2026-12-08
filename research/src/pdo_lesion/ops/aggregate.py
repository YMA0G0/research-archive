"""Aggregation of wavelet coefficients across scales.

Conventions (contract ``ops/aggregate.py``)
-------------------------------------------
* Coefficients ``coeffs``: ``(B, J, H, W)`` real.
* ``aggregate(coeffs, mode="lp", p=2.0, eps=1e-6)`` returns ``(B, 1, H, W)``.

The three modes are:
  - ``lp``   : ``( sum_j |c_j|^p + eps )**(1/p)``  (``p=2`` default → Euclidean norm).
  - ``max``  : ``max_j |c_j|``  (maximum absolute coefficient).
  - ``linear_sum`` : ``sum_j c_j``  (signed; expected to cancel for ablation).

No global state; all functions are pure and differentiable.
"""

from __future__ import annotations

import torch

__all__ = [
    "aggregate",
]


def aggregate(
    coeffs: torch.Tensor,
    mode: str = "lp",
    p: float = 2.0,
    eps: float = 1e-6,
) -> torch.Tensor:
    """Aggregate wavelet coefficients across scales into a single magnitude map.

    Parameters
    ----------
    coeffs:
        ``(B, J, H, W)`` real wavelet coefficients.
    mode:
        One of ``"lp"``, ``"max"``, ``"linear_sum"``.
    p:
        Power for the ``lp`` norm (only used if ``mode="lp"``).
    eps:
        Small constant for numerical stability in ``lp`` and ``reality`` checks.

    Returns
    -------
    ``(B, 1, H, W)`` real tensor.
    """
    coeffs = torch.as_tensor(coeffs)
    if coeffs.dim() != 4:
        raise ValueError(f"aggregate expects (B,J,H,W), got {tuple(coeffs.shape)}")
    b, j, h, w = coeffs.shape
    if mode == "lp":
        if p <= 0.0:
            raise ValueError(f"lp norm power p must be positive, got {p}")
        return ((coeffs.abs().pow(p).sum(dim=1, keepdim=True) + eps) ** (1.0 / p))
    elif mode == "max":
        return coeffs.abs().max(dim=1, keepdim=True).values
    elif mode == "linear_sum":
        return coeffs.sum(dim=1, keepdim=True)
    else:
        raise ValueError(f"unknown aggregation mode {mode!r}; expected 'lp'/'max'/'linear_sum'")
