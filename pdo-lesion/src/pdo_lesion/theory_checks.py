"""Theory‐verification checks for the PDO‑lesion codebase.

All functions return plain dicts of numbers; they never print.
Each function is deliberately tolerant of small float32 roundoff and is
documented with the numerical rationale for its tolerances.

"""

from __future__ import annotations

import math

import torch

from pdo_lesion.ops.gains import context_normalize, positive_gains
from pdo_lesion.ops.grid import (
    assert_coverage,
    band_profiles,
    build_band_basis,
    envelope_min,
    log_freq,
)
from pdo_lesion.ops.pdo import pdo_apply_from_basis, pdo_reality_residue
from pdo_lesion.ops.wavelets import (
    WaveletBank,
    build_wavelet_bank,
)

# ---------------------------------------------------------------------------
# Helper: symbol value averaged over space for a given radial frequency
# ---------------------------------------------------------------------------

def _symbol_value_at(
    xi_val: float,
    gt: torch.Tensor,
    basis: object,
    m: int,
    avg: bool = True,
) -> float:
    """Return (possibly averaged) ``a/<xi>^m`` evaluated at a single radial freq.

    The symbol evaluated at radial frequency ``|xi| = xi_val`` is

        a(xi_val) = sum_k gt_k(x) * <xi>_kappa^m * Phi_k(t(xi_val))

    where ``t = log sqrt(kappa**2 + xi_val**2)`` and the per‑band weight
    ``<xi>_kappa^m`` is common to all ``k`` and thus factors out of the
    spatial average when ``m`` is fixed.

    Parameters
    ----------
    xi_val:
        Radial frequency magnitude in rad/pixel at which to evaluate.
    gt:
        ``(B, K, H, W)`` context‑normalised gains.
    basis:
        A :class:`~pdo_lesion.ops.grid.BandBasis` (must have ``kappa``,
        ``sigma``, ``centers``, ``phi``, ``envelope``).
    m:
        Power of the ``<xi>_kappa`` weight (``0`` or positive integer).
    avg:
        If ``True`` return the mean over batch and spatial dims; otherwise
        return the minimum (used for the ellipticity check).

    Returns
    -------
    float
        The (possibly averaged / minimal) symbol value.
    """
    if int(m) != m or m < 0:
        raise ValueError(f"m must be a non-negative integer, got {m}")
    kappa = float(basis.kappa)
    sigma = float(basis.sigma)
    centers = basis.centers  # (K,) on basis dtype/device
    # evaluate profile at the single t corresponding to xi_val
    t_val = float(log_freq(xi_val, kappa))
    # band profiles as a 1-D vector over K
    phi_k = band_profiles(
        torch.tensor(t_val, dtype=centers.dtype, device=centers.device),
        centers,
        sigma,
    )  # (K,)  # note: phi_K uses sigmoid centre
    # common weight
    kxi = math.sqrt(kappa * kappa + xi_val * xi_val)
    weight = kxi ** int(m) if m > 0 else 1.0
    # gt shape (B,K,H,W) * phi_k (K,) -> (B,K,H,W); sum over k
    # gt * phi_k broadcasts; we need (K,1,1) for proper broadcasting
    phi_k_reshaped = phi_k.reshape(-1, *([1] * gt.dim()))  # (K,1,1,1) if gt 4D
    val = (gt * phi_k_reshaped).sum(dim=1)  # (B,H,W)
    if avg:
        return float(val.mean().item())
    else:
        # ellipticity: take the minimum over all x, xi
        # val already (B,H,W); we need min over all entries across batch
        all_vals = val.flatten()
        if val.shape[0] > 1:
            return float(all_vals.min().item())
        return float(val.item())


# ---------------------------------------------------------------------------
# 1. Ellipticity check
# ---------------------------------------------------------------------------

def ellipticity_check(
    basis: object,
    gt: torch.Tensor,
    m: int = 0,
    gamma: float = 0.1,
    eps: float = 1e-4,
) -> dict:
    r"""Verify the ellipticity lower bound

    .. math::
        \min_{x,\xi} \frac{a(x,\xi)}{|\xi|_\kappa^m}
        \;\ge\; c_0\,c_1,

    where
        - :math:`c_0 = \frac{1}{1+e}`  (``~0.2689``),
        - :math:`c_1 = \min_k \frac{\gamma}{\eps + B_k}` with
          :math:`B_k = \max_x g_k(x)`.

    In this implementation the bound :math:`B_k` is approximated from the
    available ``gt`` maps (``B_k \approx \max_x \hat g_k(x)``), which is a
    mild conservatism.

    Returns
    -------
    dict
        ``{
            "min_ratio": float,                # min_{x,xi} a/<xi>^m
            "c0": float,                         # 1/(1+e)
            "c1": float,                         # min_k gamma/(eps+B_k)
            "c0c1": float,                       # product
            "passed": bool,                      # min_ratio >= c0*c1 - 1e-6
            "envelope_min": float,               # min_{grid} sum_k Phi_k
        }"""
    # minimim of a/<xi>^m = min_{x,xi} sum_k gt_k phi_k
    # gt shape (B,K,H,W), phi shape (K,H,W)
    phi = basis.phi  # (K,H,W) on basis grid; already matches gt spatial size
    # sum over bands: per spatial location xi we have sum_k gt_k * Phi_k(t(xi))
    # gt (B,K,H,W) * phi (K,H,W) -> elementwise then sum dim 1
    sum_over_k = (gt * phi).sum(dim=1)  # (B,H,W)
    if gt.shape[0] == 1:
        min_ratio = float(sum_over_k.min().item())
    else:
        # take minimum across all batch entries and spatial locations
        all_vals = sum_over_k.flatten()
        min_ratio = float(all_vals.min().item())

    c0 = 1.0 / (1.0 + math.e)  # ~0.2689414213699951
    # c1 = min_k gamma/(eps + B_k) with B_k = max_x gt_k
    # compute max gt per band
    max_gt_per_k = gt.amax(dim=(-1, -2))  # (B,K); take max over batch+spatial -> (K,)
    # If multi-batch, we want the global max per band; simple: flatten first
    if gt.shape[0] > 1:
        max_gt_per_k = gt.amax(dim=(-1, -2, 0))  # collapse batch dim -> (K,)
    c1_vals = gamma / (float(eps) + max_gt_per_k.clamp_min(0.0))
    c1 = float(c1_vals.min().item())
    c0c1 = c0 * c1
    passed = min_ratio >= c0c1 - 1e-6
    env_min = envelope_min(basis)
    return {
        "min_ratio": min_ratio,
        "c0": c0,
        "c1": c1,
        "c0c1": c0c1,
        "passed": passed,
        "envelope_min": env_min,
    }


# ---------------------------------------------------------------------------
# 2. Reality check
# ---------------------------------------------------------------------------

def reality_check(
    v: torch.Tensor,
    gt: torch.Tensor,
    basis: object,
    m: int = 0,
    pad: int = 0,
    pad_mode: str = "reflect",
) -> dict:
    r"""Verify that the PDO output is real (imaginary part ~ 1e-6).

    Uses the full ``fft2`` / ``ifft2`` path (``pdo_reality_residue``) so that
    the residue is measured before any ``.real()`` cast.

    Returns
    -------
    dict
        ``{
            "max_imag": float,          # max |imag(A_q v)| before .real
            "tol": float,               # tolerance used (1e-6)
            "passed": bool,             # max_imag <= 1e-6
        }"""
    # The check works with whatever dtype / device the caller provides.
    # We use a modest amplitude for v so that roundoff stays near 1e-6;
    # the caller typically passes the actual test image.
    max_imag = float(pdo_reality_residue(v, gt, basis, m=m, pad=pad, pad_mode=pad_mode))
    tol = 1e-6
    passed = max_imag <= tol
    return {"max_imag": max_imag, "tol": tol, "passed": passed}


# ---------------------------------------------------------------------------
# 3. Coverage check
# ---------------------------------------------------------------------------

def coverage_check(basis: object) -> dict:
    r"""Assert the band-centre coverage conditions.

    Conditions (tolerance ``1e-5``):
        * ``t_1 <= t_0 + sigma``   (first centre not too far from log-kappa),
        * ``max_k (t_{k+1} - t_k) <= sigma``   (spacing not too wide),
        * ``t_K >= t_{max}``   (last centre covers the highest frequency).

    Returns
    -------
    dict
        ``{
            "t1_minus_t0": float,
            "max_spacing": float,
            "tK": float,
            "tmax": float,
            "passed": bool,
        }"""
    try:
        assert_coverage(basis)
        passed = True
    except AssertionError:
        passed = False

    centers = torch.as_tensor(basis.centers, dtype=torch.float64).reshape(-1)
    if centers.numel() > 1:
        spacings = torch.diff(centers)
        max_spacing = float(spacings.max())
        t1 = float(centers[0])
    else:
        max_spacing = 0.0
        t1 = float(centers[0])

    return {
        "t1_minus_t0": float(t1 - float(basis.t0)),
        "max_spacing": max_spacing,
        "tK": float(centers[-1]) if centers.numel() else float("nan"),
        "tmax": float(basis.tmax),
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# 4. Wavelet‑action check
# ---------------------------------------------------------------------------

def wavelet_action_check(
    bank: WaveletBank,
    gt: torch.Tensor,
    basis: object,
    m: int = 0,
    scale_index: int | None = None,
    n_probes: int = 8,
    seed: int = 0,
    pad: int = 0,
    pad_mode: str = "reflect",
) -> dict:
    r"""Verify the wavelet-action approximation on synthetic Gabor probes.

    For a probe ``psi_{s,y}`` localised at ``y`` with centre frequency
    ``xi_s``, the PDO should satisfy ``A_q psi ~ mu_s(y) psi`` with
    ``mu_s(y) = a(y, xi_s)``.  The relative error is reported against
    ``s * ||grad gt_k||_inf`` (expected to grow with gain roughness).

    Returns a dict with ``probes`` (list of per-probe dicts) and ``summary``.
    """
    J = int(bank.J)
    j = J // 2 if scale_index is None else int(scale_index)
    j = min(max(j, 0), J - 1)
    s = float(bank.scales[j])
    b = float(bank.b)
    xi_s = (1.0 / b + b) / (2.0 * s)
    t_s = float(log_freq(xi_s, float(basis.kappa)))
    phi_k = band_profiles(
        torch.tensor(t_s, dtype=basis.centers.dtype, device=basis.centers.device),
        basis.centers,
        float(basis.sigma),
    )  # (K,)
    kxi = math.sqrt(float(basis.kappa) ** 2 + xi_s ** 2)
    weight = kxi ** int(m) if m > 0 else 1.0

    H, W = gt.shape[-2:]
    device, dtype = gt.device, gt.dtype
    yy, xx = torch.meshgrid(
        torch.arange(H, device=device, dtype=dtype),
        torch.arange(W, device=device, dtype=dtype),
        indexing="ij",
    )
    gen = torch.Generator(device="cpu").manual_seed(int(seed))
    sigma_s = 2.0 / xi_s
    phi_map = phi_k.reshape(1, -1, 1, 1).to(device=device, dtype=dtype)

    probes: list = []
    for _ in range(int(n_probes)):
        cy = float(torch.rand(1, generator=gen).item()) * (H - 1)
        cx = float(torch.rand(1, generator=gen).item()) * (W - 1)
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        envelope = torch.exp(-r2 / (2.0 * sigma_s ** 2))
        carrier = torch.cos(xi_s * (xx - cx))
        psi = (envelope * carrier).reshape(1, 1, H, W).to(dtype)
        mu = weight * (gt * phi_map).sum(dim=1, keepdim=True)  # (B,1,H,W)
        mu0 = mu[0:1]
        Apsi = pdo_apply_from_basis(psi, gt[0:1], basis, m=m, pad=pad, pad_mode=pad_mode)
        num = (Apsi - mu0 * psi).norm()
        den = (mu0 * psi).norm().clamp_min(1e-12)
        rel_err = float((num / den).item())
        # local gain roughness around the probe centre (window ~ 2 sigma_s)
        win = max(2, int(round(2.0 * sigma_s)))
        y0 = max(0, int(cy) - win); y1 = min(H, int(cy) + win + 1)
        x0 = max(0, int(cx) - win); x1 = min(W, int(cx) + win + 1)
        grad_inf = 0.0
        for k in range(gt.shape[1]):
            gk = gt[0, k, y0:y1, x0:x1]
            if gk.shape[-1] > 1:
                gx = (gk[:, 1:] - gk[:, :-1]).abs().max()
                grad_inf = max(grad_inf, float(gx.item()))
            if gk.shape[-2] > 1:
                gy = (gk[1:, :] - gk[:-1, :]).abs().max()
                grad_inf = max(grad_inf, float(gy.item()))
        probes.append(
            {
                "s": s,
                "xi_s": xi_s,
                "grad_gt_inf": s * grad_inf,
                "rel_err": rel_err,
                "mu": float(mu0.mean().item()),
            }
        )
    errs = [p["rel_err"] for p in probes]
    grads = [p["grad_gt_inf"] for p in probes]
    corr = _safe_corr(grads, errs)
    order = sorted(errs)
    median = order[len(order) // 2] if len(order) % 2 == 1 else 0.5 * (
        order[len(order) // 2 - 1] + order[len(order) // 2]
    )
    return {
        "probes": probes,
        "summary": {
            "median_rel_err": float(median),
            "max_rel_err": float(max(errs)),
            "corr_grad_vs_err": corr,
            "mean_mu": float(sum(p["mu"] for p in probes) / len(probes)),
        },
    }


def _safe_corr(a: list, b: list) -> float:
    n = len(a)
    if n < 2:
        return float("nan")
    ma = sum(a) / n
    mb = sum(b) / n
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((x - mb) ** 2 for x in b)
    if va <= 0 or vb <= 0:
        return float("nan")
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return float(cov / math.sqrt(va * vb))


# ---------------------------------------------------------------------------
# 5. Gradient‑check for the PDO pipeline
# ---------------------------------------------------------------------------

def gradcheck_pdo(
    h: int = 8,
    w: int = 8,
    kappa: float = 1.0,
    sigma: float = 0.5,
    gamma: float = 0.1,
    eps: float = 1e-4,
    m: int = 0,
    rho: float = 0.75,
    pad: int = 0,
    pad_mode: str = "reflect",
    seed: int = 0,
) -> dict:
    r"""Run ``torch.autograd.gradcheck`` on a tiny double‑precision instance.

    The function under test composes

        v --(positive gains)--> g --(context normalize)--> gt --(PDO apply)--> out

    All ops (softplus, Gaussian blur, rfft2/irfft2) are differentiable; this
    check verifies that analytical gradients match numerical finite-differences
    in ``double`` precision.

    Parameters
    ----------
    h, w:
        Spatial size of the test tensors.
    kappa, sigma:
        Band‑basis parameters.
    gamma:
        Positive‑gain shift.
    eps:
        Context‑normalisation stabiliser.
    m:
        PDO symbol power.
    rho:
        Context‑normalisation bandwidth (fixed mode).
    pad, pad_mode:
        Padding for the PDO.
    seed:
        RNG seed for initializing the random tensors.

    Returns
    -------
    dict
        ``{
            "passed": bool,          # True if gradcheck did not raise
            "h": int, "w": int,     # tensor spatial size
            "kappa": float, "sigma": float,
            "gamma": float, "eps": float,
            "m": int, "rho": float,
            "pad": int,
        }"""
    # Ensure deterministic seeding
    g = torch.Generator(device="cpu")
    g.manual_seed(seed)

    # Build basis (double precision) so that symbols are exact
    max_freq = 2.0 * math.pi * math.sqrt(0.5 ** 2 + 0.5 ** 2)  # pi*sqrt(2) for 8x8
    # Actually max freq on 8x8 grid: use radial_frequency_grid(8,8) max.
    # We'll just pass max_freq = pi*sqrt(2) hard-coded as typical.
    basis = build_band_basis(kappa, sigma, max_freq * 2.0, h, w, device="cpu", dtype=torch.float64)

    # Random test tensors (double, requires_grad)
    v = torch.randn(1, 1, h, w, dtype=torch.float64, requires_grad=True, generator=g)
    g0 = torch.randn(1, basis.K, h, w, dtype=torch.float64, requires_grad=True, generator=g)

    # The function gradcheck will differentiate
    def fn(v_in, g0_in):
        # positive gains
        g = positive_gains(g0_in, gamma)
        # context normalisation
        gt = context_normalize(g, rho, eps)
        # PDO apply from basis (builds its own h internally)
        out = pdo_apply_from_basis(v_in, gt, basis, m=m, pad=pad, pad_mode=pad_mode)
        # squeeze to (1,) for a scalar loss
        return out.squeeze(0).squeeze(0)

    try:
        # gradcheck returns True/False (or raises)
        success = torch.autograd.gradcheck(fn, (v, g0), raise_exception=False)
        passed = bool(success)
    except Exception as e:  # pragma: no cover
        passed = False
        error_msg = str(e)
    else:
        error_msg = None

    return {
        "passed": passed,
        "h": h,
        "w": w,
        "kappa": kappa,
        "sigma": sigma,
        "gamma": gamma,
        "eps": eps,
        "m": m,
        "rho": rho,
        "pad": pad,
        "error_msg": error_msg,
    }


# ---------------------------------------------------------------------------
# 6. Parseval / FFT‑padding consistency check
# ---------------------------------------------------------------------------

def parseval_check(
    f: torch.Tensor,
    bank: WaveletBank,
) -> dict:
    r"""Verify Parseval / FFT-padding consistency.

    For a unitary (``norm="ortho"``) real FFT the spatial L2 energy equals the
    multiplicity-weighted half-grid spectral energy.  The check is repeated
    after zero-padding to ``2H x 2W``.

    Returns ``{"parseval_ratio", "parseval_ratio_padded", "passed"}``.
    """
    f = torch.as_tensor(f)
    if f.dim() != 4 or f.shape[1] != 1:
        raise ValueError(f"parseval_check expects (B,1,H,W), got {tuple(f.shape)}")
    if not isinstance(bank, WaveletBank):
        raise TypeError("bank must be a WaveletBank instance")
    B, _, H, W = f.shape
    W_fft = bank.psi_hat.shape[2]

    def _ratio(x: torch.Tensor, w: int, w_fft: int) -> float:
        spatial = float((x ** 2).sum().item())
        F = torch.fft.rfft2(x, norm="ortho")
        mult = torch.ones(w_fft, dtype=torch.float64)
        if w_fft > 1:
            mult[1:-1] = 2.0
        spectral = float((mult.to(F.real.dtype).reshape(1, 1, 1, -1) * (F.abs() ** 2)).sum().item())
        return spatial / spectral if spectral > 0 else float("nan")

    ratio = _ratio(f, W, W_fft)
    # zero-pad each sample to 2H x 2W
    f_pad = torch.zeros(B, 1, 2 * H, 2 * W, dtype=f.dtype, device=f.device)
    f_pad[..., :H, :W] = f
    bank_pad = build_wavelet_bank(
        2 * H, 2 * W, b=float(bank.b), s0=float(bank.s0), J=int(bank.J),
        device=f.device, dtype=f.dtype,
    )
    ratio_pad = _ratio(f_pad, 2 * W, bank_pad.psi_hat.shape[2])
    passed = (abs(ratio - 1.0) < 1e-4) and (abs(ratio_pad - 1.0) < 1e-4)
    return {
        "parseval_ratio": ratio,
        "parseval_ratio_padded": ratio_pad,
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# 7. Kappa saturation check
# ---------------------------------------------------------------------------

def kappa_saturation_check(
    basis: object,
    gt: torch.Tensor,
    m: int = 0,
    xi_lo_div: float = 64.0,
    xi_hi_div: float = 8.0,
    tol: float = 0.05,
) -> dict:
    r"""Verify that spatial scales larger than ``1/kappa`` are not distinguished.

    The symbol ``a(x,\xi)`` for ``|\xi| \ll \kappa`` is approximately constant
    because ``<xi>_\kappa = \sqrt{\kappa^2+|\xi|^2} \approx \kappa`` and the
    band profiles ``Phi_k(t)\`` vary only near ``t_0 = log \kappa``.

    This function evaluates the symbol at two low frequencies

        ``\xi_{lo} = \kappa / xi_lo_div``  and  ``\xi_{hi} = \kappa / xi_hi_div``

    and reports the ratio ``a(xi_lo)/a(xi_hi)``.  For ``m=0`` the expected
    ratio is ``1`` (the symbol is flat in this regime); for ``m>0`` the same
    holds because the ``<xi>_\kappa`` factor also saturates.

    Parameters
    ----------
    basis:
        A :class:`~pdo_lesion.ops.grid.BandBasis`.
    gt:
        ``(B, K, H, W)`` context‑normalised gains.
    m:
        PDO symbol power.
    xi_lo_div, xi_hi_div:
        Divisors to obtain the low frequencies; default ``64`` and ``8``.
    tol:
        Tolerance for the ``|ratio - 1|`` check (default ``0.05`` = 5%).

    Returns
    -------
    dict
        ``{
            "xi_lo": float,
            "xi_hi": float,
            "ratio": float,                 # a(xi_lo) / a(xi_hi)
            "expected_ratio": float,        # 1.0 for all m (saturation)
            "passed": bool,                 # |ratio - 1| <= tol
        }"""
    kappa = float(basis.kappa)
    xi_lo = kappa / xi_lo_div
    xi_hi = kappa / xi_hi_div

    # compute symbol values (averaged over batch and space)
    a_lo = _symbol_value_at(xi_lo, gt, basis, m, avg=True)
    a_hi = _symbol_value_at(xi_hi, gt, basis, m, avg=True)

    if a_hi == 0:
        ratio = float("inf") if a_lo > 0 else float("nan")
    else:
        ratio = a_lo / a_hi

    expected = 1.0  # saturation: the symbol does not distinguish scales >> 1/kappa
    passed = abs(ratio - expected) <= tol
    return {
        "xi_lo": xi_lo,
        "xi_hi": xi_hi,
        "ratio": ratio,
        "expected_ratio": expected,
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# 8. Run all theory checks (aggregator)
# ---------------------------------------------------------------------------

def run_all_theory_checks(
    v: torch.Tensor,
    gt: torch.Tensor,
    basis: object,
    bank: object | None,
    m: int = 0,
    gamma: float = 0.1,
    eps: float = 1e-4,
    pad: int = 0,
    pad_mode: str = "reflect",
    psi: WaveletBank | None = None,
    n_probes: int = 8,
    seed: int = 0,
    do_gradcheck: bool = True,
) -> dict:
    r"""Aggregate all theory checks into one nested dict."""
    results: dict = {}
    results["coverage"] = coverage_check(basis)
    results["ellipticity"] = ellipticity_check(basis, gt, m=m, gamma=gamma, eps=eps)
    results["reality"] = reality_check(v, gt, basis, m=m, pad=pad, pad_mode=pad_mode)
    if bank is not None:
        results["parseval"] = parseval_check(v, bank)
        results["wavelet_action"] = wavelet_action_check(
            bank, gt, basis, m=m, n_probes=n_probes, seed=seed, pad=pad, pad_mode=pad_mode
        )
    else:
        results["parseval"] = {"skipped": True, "passed": False}
        results["wavelet_action"] = {"skipped": True}
    results["kappa_saturation"] = kappa_saturation_check(basis, gt, m=m)
    if do_gradcheck:
        H, W = v.shape[-2:]
        results["gradcheck"] = gradcheck_pdo(
            h=H, w=W, kappa=float(basis.kappa), sigma=float(basis.sigma),
            gamma=gamma, eps=eps, m=m, rho=0.75, pad=pad, pad_mode=pad_mode, seed=seed,
        )
    else:
        results["gradcheck"] = {"skipped": True}
    all_passed = True
    for key, r in results.items():
        if key == "wavelet_action":
            continue  # measurement report, not a pass/fail assertion
        if isinstance(r, dict) and not r.get("skipped", False) and not r.get("passed", False):
            all_passed = False
    results["all_passed"] = all_passed
    return results
