"""Exact, deterministic sign-flip and Holm helpers for Stage 4.

Shared by reports/_stage4_analysis.py and analysis/stage4_patient_level.py so
that the report and the standalone analysis cannot drift apart.

Why exact rather than sampled
-----------------------------
The subject counts here are small (n <= 21 patients), so the full sign-flip
enumeration is 2**21 = 2,097,152 patterns and is cheap.  It removes the
Monte-Carlo floor entirely and makes every p-value a deterministic function of
the data: no RNG, no seed, no sampling error, and no dependence on a stored
seed that could silently change a reported number.

A sign-flip test multiplies each observation by an independent +/-1.  It must
NOT permute the values: permuting indices reorders a fixed multiset, leaving the
mean invariant up to floating-point summation order, which makes the
"as-or-more-extreme" comparison a coin flip decided by ~1e-17 rounding noise.
That mistake is what produced the retired "min raw p = 0.081" figure; see
reports/_stage4_analysis.py::per_bin_effects.
"""
from __future__ import annotations

import numpy as np

# Largest subject count we are willing to enumerate 2**n for. 21 -> 2**21 = 2.1M.
MIN_ATTENUATED = 24

__all__ = ["signflip_exact", "signflip_floor", "holm", "MIN_ATTENUATED"]


def signflip_exact(v) -> tuple[float, int, int]:
    """Exact two-sided sign-flip p for the mean of `v`.

    Enumerates all 2**n sign patterns with the doubling recurrence
    ``S <- {s + x, s - x : s in S}``, so only a length-2**n float array is ever
    materialised (16 MiB at n = 21).

    The p-value is two-sided by symmetry: it is the fraction of sign patterns
    whose |mean| is at least as large as the observed |mean|.

    Returns ``(p, n_patterns, n_at_least_as_extreme)``.
    """
    v = np.asarray(v, dtype=float)
    v = v[~np.isnan(v)]
    n = v.size
    if n == 0:
        return float("nan"), 0, 0
    if n > MIN_ATTENUATED:
        raise ValueError(
            f"refusing to enumerate 2**{n} patterns; caller must subset first")
    sums = np.zeros(1, dtype=float)
    for x in v:
        sums = np.concatenate((sums + x, sums - x))
    obs = abs(v.sum())
    # Guard against a pattern scoring as a tie purely through summation order.
    tol = 1e-12 * max(1.0, obs)
    n_ext = int(np.count_nonzero(np.abs(sums) >= obs - tol))
    return n_ext / sums.size, int(sums.size), n_ext


def signflip_floor(n: int) -> float:
    """Smallest attainable two-sided sign-flip p with ``n`` subjects.

    Equals 2 / 2**n: only the two all-plus and all-minus sign patterns achieve
    the largest possible |sum|.  Note this floor is BELOW any Holm-adjusted
    threshold in this study -- with n = 15 it is 6.10e-05, comfortably under the
    Holm-48 requirement of 0.05/48 = 1.04e-03 -- so a stratum is limited by how
    many of its patients share a sign, not by the enumeration itself.
    """
    return 2.0 / (2 ** n)


def holm(p: dict) -> dict:
    """Holm step-down adjustment over a family of raw p-values."""
    items = [(k, v) for k, v in p.items()
             if v is not None and np.isfinite(v)]
    m = len(items)
    out, run = {}, 0.0
    for i, (k, v) in enumerate(sorted(items, key=lambda kv: kv[1])):
        run = max(run, min(1.0, (m - i) * v))  # enforce monotonicity
        out[k] = run
    return out