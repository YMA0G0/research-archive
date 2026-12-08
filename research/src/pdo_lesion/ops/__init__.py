"""Re‑export all public names from the ``ops`` package.

This means that ``from pdo_lesion.ops import ...`` brings in every function
and class defined in the sub‑modules of the ``ops`` subpackage.
"""

from pdo_lesion.ops.aggregate import aggregate
from pdo_lesion.ops.gains import (
    band_rhos,
    context_normalize,
    gaussian_blur,
    positive_gains,
)
from pdo_lesion.ops.grid import (
    assert_coverage,
    band_centers,
    band_profiles,
    build_band_basis,
    envelope_min,
    log_freq,
    radial_frequency_grid,
    symbol_h,
)
from pdo_lesion.ops.pdo import (
    pdo_apply,
    pdo_apply_from_basis,
    pdo_reality_residue,
)
from pdo_lesion.ops.wavelets import (
    WaveletBank,
    build_wavelet_bank,
    wavelet_coeffs,
    wavelet_magnitudes,
)

__all__ = [
    "assert_coverage",
    "band_centers",
    "band_profiles",
    "build_band_basis",
    "envelope_min",
    "log_freq",
    "radial_frequency_grid",
    "symbol_h",
    "gaussian_blur",
    "positive_gains",
    "band_rhos",
    "context_normalize",
    "WaveletBank",
    "build_wavelet_bank",
    "wavelet_coeffs",
    "wavelet_magnitudes",
    "pdo_apply",
    "pdo_apply_from_basis",
    "pdo_reality_residue",
    "aggregate",
]
