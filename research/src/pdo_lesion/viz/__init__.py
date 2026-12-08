"""Visualization helpers for the PDO-lesion pilot.

All figures are saved as PNG (>=200 dpi) and PDF with a consistent
colorblind-safe (Okabe-Ito) palette, labeled axes, titles and seed annotations.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Okabe-Ito colourblind-safe palette
OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

STYLE = {
    "figure.dpi": 200,
    "savefig.dpi": 220,
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "figure.autolayout": True,
}


def set_style() -> None:
    plt.rcParams.update(STYLE)


def save_figure(fig: plt.Figure, name: str, fig_dir: str | Path, seed: Optional[int] = None) -> Dict[str, str]:
    """Save a figure as PNG (220 dpi) and PDF; return paths."""
    fig_dir = Path(fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.suptitle(fig._suptitle.get_text() if fig._suptitle else name.replace("_", " "), y=1.01, fontsize=11)
    if seed is not None:
        fig.text(0.99, 0.01, f"seed={seed}", ha="right", va="bottom", fontsize=7, color="0.4")
    png = fig_dir / f"{name}.png"
    pdf = fig_dir / f"{name}.pdf"
    fig.savefig(png, dpi=220, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return {"png": str(png), "pdf": str(pdf)}


def fig01_dataset_samples(dataset, fig_dir, n=8, seed=None):
    """Images, masks, distractor overlays with radius/CNR annotations."""
    set_style()
    fig, axes = plt.subplots(n, 3, figsize=(9, 2.2 * n), squeeze=False)
    for i in range(n):
        s = dataset[i]
        axes[i, 0].imshow(s.image[0].numpy(), cmap="gray", vmin=0, vmax=1)
        r = [float(x) for x in s.radius if x > 0]
        c = [float(x) for x in s.cnr if x > 0]
        axes[i, 0].set_title(f"image {s.index}: r={[round(x,1) for x in r]} CNR={[round(x,1) for x in c]}")
        axes[i, 1].imshow(s.mask[0].numpy(), cmap="viridis", vmin=0, vmax=1)
        axes[i, 1].set_title("lesion mask")
        axes[i, 2].imshow(s.image[0].numpy(), cmap="gray", vmin=0, vmax=1)
        if float(s.distractor_mask.max()) > 0:
            axes[i, 2].imshow(np.ma.masked_where(s.distractor_mask[0].numpy() < 0.5,
                                                 s.distractor_mask[0].numpy()),
                              cmap="autumn", alpha=0.6)
        dtypes = [int(t) for t in s.distractor_type if t > 0]
        axes[i, 2].set_title(f"distractor types {dtypes}")
        for ax in axes[i]:
            ax.axis("off")
    fig.suptitle("fig01 — synthetic dataset samples")
    return save_figure(fig, "fig01_dataset_samples", fig_dir, seed)


def fig02_pipeline_walkthrough(model, dataset, device, fig_dir, indices=(0, 1, 2), seed=None):
    """Row-wise CNN stage vs PDO stage visualisation for 3 test images."""
    set_style()
    rows = list(indices)
    # columns: input | CNN feature PC1 | gt band1 | gt band2 | A_q v | |W| mean | S_p | pred | GT
    ncols = 9
    fig, axes = plt.subplots(len(rows), ncols, figsize=(2.0 * ncols, 2.0 * len(rows)), squeeze=False)
    for ri, idx in enumerate(rows):
        s = dataset[idx]
        x = s.image.unsqueeze(0).to(device)
        lg, it = model(x, return_intermediates=True)
        feats = it.get("cnn_features")
        gt = it.get("gt")
        f1 = feats[0, 0].detach().cpu().numpy() if feats is not None else np.zeros_like(s.image[0].numpy())
        g1 = gt[0, 0].detach().cpu().numpy() if gt is not None else np.zeros_like(s.image[0].numpy())
        g2 = gt[0, min(1, gt.shape[1]-1)].detach().cpu().numpy() if gt is not None else np.zeros_like(s.image[0].numpy())
        panels = [
            s.image[0].numpy(), f1, g1, g2,
            it["A_q_v"][0, 0].detach().cpu().numpy(),
            it["wavelet_coeffs"][0].abs().mean(0).detach().cpu().numpy(),
            it["aggregated"][0, 0].detach().cpu().numpy(),
            torch.sigmoid(lg[0, 0]).detach().cpu().numpy(),
            s.mask[0].numpy(),
        ]
        titles = ["input q", "CNN PC1", "gt band 1", "gt band 2", "A_q v", "|W_s| mean", "S_p", "prediction", "GT"]
        for ci, (img, title) in enumerate(zip(panels, titles)):
            ax = axes[ri, ci]
            ax.imshow(img, cmap="viridis" if ci in (1,2,3,5,6,7) else "gray")
            ax.set_title(title if ri == 0 else "")
            ax.axis("off")
        if ri == 0:
            for ci in (0, 1, 2, 3):
                axes[ri, ci].set_title(titles[ci] + "\n[CNN stage]", color=OKABE_ITO[5])
            for ci in (4, 5, 6, 7):
                axes[ri, ci].set_title(titles[ci] + "\n[PDO stage]", color=OKABE_ITO[2])
    fig.suptitle("fig02 — pipeline walkthrough (CNN stage vs PDO stage)")
    return save_figure(fig, "fig02_pipeline_walkthrough", fig_dir, seed)


def fig03_symbol_envelope(model, dataset, device, fig_dir, seed=None):
    """Radial symbol at lesion/background/distractor pixels + fixed phi_k basis."""
    from pdo_lesion.ops.grid import band_profiles, log_freq
    set_style()
    s = dataset[0]
    x = s.image.unsqueeze(0).to(device)
    _, it = model(x, return_intermediates=True)
    gt = it["gt"][0].detach().cpu()
    kappa, sigma = model.kappa, model.sigma
    basis = model._basis(s.image.shape[-2], s.image.shape[-1], device, x.dtype)
    ts = np.linspace(0, float(basis.tmax) + 0.4, 200)
    t = torch.tensor(ts, dtype=torch.float32)
    phi = band_profiles(t, basis.centers.cpu(), sigma).numpy()

    # pixel choices
    mask = s.mask[0].numpy()
    dm = s.distractor_mask[0].numpy()
    if (mask > 0.5).any():
        ly, lx = np.argwhere(mask > 0.5)[0]
    else:
        ly, lx = mask.shape[0]//2, mask.shape[1]//2
    by, bx = 3, 3
    dyy, dxx = (np.argwhere(dm > 0.5)[0] if (dm > 0.5).any() else (ly, lx))

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for k in range(phi.shape[0]):
        ax[0].plot(ts, phi[k], color=OKABE_ITO[k % len(OKABE_ITO)], label=f"phi_{k+1}")
    ax[0].set(xlabel="t = log <xi>_kappa", ylabel="Phi_k(t)", title="fixed band basis")
    ax[0].legend(ncol=2)
    for (yy, xx, name, col) in [(ly, lx, "lesion", OKABE_ITO[4]),
                                 (by, bx, "background", OKABE_ITO[0]),
                                 (dyy, dxx, "distractor", OKABE_ITO[5])]:
        a = (gt[:, yy, xx].numpy() @ phi)
        ax[1].plot(ts, a, label=name, color=col)
    ax[1].set(xlabel="t = log <xi>_kappa", ylabel="a(x,xi)/<xi>^m", title="symbol at pixels")
    ax[1].legend()
    fig.suptitle("fig03 — radial symbol envelope")
    return save_figure(fig, "fig03_symbol_envelope", fig_dir, seed)


def _line_plot_from_results(results, key, models, xlabel, title, name, fig_dir, seed=None):
    set_style()
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for mi, m in enumerate(models):
        sub = results.get(m, {})
        vals = sub.get(key, {})
        xs, ys = [], []
        for b, d in vals.items():
            if isinstance(d, dict) and np.isfinite(d.get("auroc", np.nan)):
                lo = float(b.split("[")[1].split(",")[0])
                xs.append(lo)
                ys.append(d["auroc"])
        if xs:
            ax.plot(xs, ys, marker="o", label=m, color=OKABE_ITO[mi % len(OKABE_ITO)])
    ax.set(xlabel=xlabel, ylabel="pixel AUROC", title=title)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.suptitle(name)
    return save_figure(fig, name, fig_dir, seed)


def fig04_main_results(rows, fig_dir, seed=None):
    """Metric vs radius and vs CNR for all models, mean +/- std across seeds."""
    set_style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for name in sorted({r["model"] for r in rows}):
        sub = [r for r in rows if r["model"] == name]
        for ax, mode in zip(axes, ("radius", "cnr")):
            key = "test_by_radius"
            entries = sub[0].get(key, {})
            xs, ys = [], []
            for b, d in entries.items():
                if isinstance(d, dict) and np.isfinite(d.get("auroc", np.nan)):
                    lo = float(b.split("[")[1].split(",")[0])
                    xs.append(lo); ys.append(d["auroc"])
            if xs:
                ax.plot(xs, ys, marker="o", label=name, color=OKABE_ITO[MODEL_ORDER.index(name) % len(OKABE_ITO)] if name in MODEL_ORDER else None)
    axes[0].set(xlabel="lesion radius (px, bin lower edge)", ylabel="pixel AUROC", title="vs radius")
    axes[1].set(xlabel="CNR bin", ylabel="pixel AUROC", title="vs CNR")
    for ax in axes:
        ax.legend(fontsize=7); ax.grid(alpha=0.3)
    fig.suptitle("fig04 — main results by radius / CNR")
    return save_figure(fig, "fig04_main_results", fig_dir, seed)

MODEL_ORDER = ["M0", "M1", "M2", "M3", "M4", "M5", "M6"]


def fig05_interventions(analysis, fig_dir, seed=None):
    set_style()
    A = analysis.get("A_interventions", {})
    B = analysis.get("B_leakage_probe", {})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    names = list(A.get("interventions", {}).keys())
    vals = [A["interventions"][n].get("delta_auroc", 0) for n in names]
    cols = [OKABE_ITO[4] if v < -0.01 else OKABE_ITO[0] for v in vals]
    axes[0].barh(names, vals, color=cols)
    axes[0].axvline(0, color="k", lw=0.8)
    axes[0].set(xlabel="delta pixel AUROC vs baseline", title="(A) test-time interventions")
    keys = ["probe_test_auroc", "m0_test_auroc"]
    axes[1].bar([0, 1], [B.get(k, 0) for k in keys], color=[OKABE_ITO[5], OKABE_ITO[2]])
    axes[1].set_xticks([0, 1]); axes[1].set_xticklabels(["1x1 probe\n(frozen CNN)", "M0"])
    axes[1].set(ylabel="pixel AUROC", title="(B) leakage probe")
    fig.suptitle("fig05 — interventions and leakage probe")
    return save_figure(fig, "fig05_intervention_results", fig_dir, seed)


def fig06_decomposition(analysis, fig_dir, seed=None):
    set_style()
    C = analysis.get("C_decomposition", {}).get("models", {})
    models = [m for m in MODEL_ORDER if m in C]
    aurocs = [C[m]["overall"]["auroc"] for m in models]
    auprcs = [C[m]["overall"]["auprc"] for m in models]
    x = np.arange(len(models)); w = 0.38
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.bar(x - w/2, aurocs, w, label="pixel AUROC", color=OKABE_ITO[2])
    ax.bar(x + w/2, auprcs, w, label="pixel AUPRC", color=OKABE_ITO[0])
    ax.set_xticks(x); ax.set_xticklabels(models); ax.legend(); ax.grid(axis="y", alpha=0.3)
    ax.set(ylabel="metric value", title="M1/M2/M3/M4/M0 contribution decomposition")
    fig.suptitle("fig06 — decomposition")
    return save_figure(fig, "fig06_decomposition", fig_dir, seed)


def fig07_gain_statistics(analysis, fig_dir, seed=None):
    set_style()
    D = analysis.get("D_gain_statistics", {}).get("bands", [])
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for i, band in enumerate(D):
        vals = np.asarray(band.get("hist_values", []))
        if vals.size:
            axes[0].hist(vals, bins=30, alpha=0.4, label=f"band {band['band']}", color=OKABE_ITO[i % len(OKABE_ITO)])
    axes[0].set(xlabel="gt_k", ylabel="count", title="gain histograms"); axes[0].legend(fontsize=7)
    labels = ["lesion", "background", "distractor"]
    keys = ["mean_inside_lesion", "mean_background", "mean_distractor"]
    for i, band in enumerate(D):
        ys = [band.get(k, 0) for k in keys]
        axes[1].bar(np.arange(3) + i*0.12, ys, width=0.12, label=f"band {band['band']}", color=OKABE_ITO[i % len(OKABE_ITO)])
    axes[1].set_xticks(np.arange(3) + 0.2); axes[1].set_xticklabels(labels)
    axes[1].set(ylabel="mean gt_k", title="gain by region"); axes[1].legend(fontsize=7)
    fig.suptitle("fig07 — gain statistics")
    return save_figure(fig, "fig07_gain_statistics", fig_dir, seed)


def fig08_coherence(analysis, fig_dir, seed=None):
    set_style()
    E = analysis.get("E_coherence", {})
    models = list(E.keys())
    x = np.arange(len(models)); w = 0.38
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.bar(x - w/2, [E[m].get("fpr_type_b", 0) for m in models], w, label="FPR on distractor (b)", color=OKABE_ITO[5])
    ax.bar(x + w/2, [E[m].get("recall_type_c", 0) for m in models], w, label="recall on (c)", color=OKABE_ITO[2])
    ax.set_xticks(x); ax.set_xticklabels(models); ax.legend(); ax.grid(axis="y", alpha=0.3)
    ax.set(ylabel="rate @ threshold", title="local-context coherence")
    fig.suptitle("fig08 — coherence on distractors")
    return save_figure(fig, "fig08_coherence_distractors", fig_dir, seed)


def fig09_aggregation(analysis, fig_dir, seed=None):
    set_style()
    F = analysis.get("F_aggregation", {})
    modes = list(F.get("modes", {}).keys())
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    axes[0].bar(modes, [F["modes"][m]["auroc"] for m in modes], color=OKABE_ITO[:len(modes)])
    axes[0].set(ylabel="pixel AUROC", title="aggregation comparison")
    demo = F.get("cancellation_demo", {})
    axes[1].bar(list(demo.keys()), [demo[k] for k in demo], color=OKABE_ITO[:len(demo)])
    axes[1].set(ylabel="response magnitude", title="opposite-sign cancellation demo")
    fig.suptitle("fig09 — aggregation modes")
    return save_figure(fig, "fig09_aggregation", fig_dir, seed)


def fig10_theory_checks(theory, fig_dir, seed=None):
    set_style()
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    # envelope
    env = theory.get("ellipticity", {}).get("envelope", None)
    ts = np.linspace(0, 4, 200)
    if env is not None:
        axes[0].plot(ts, env, color=OKABE_ITO[2])
    axes[0].set(xlabel="t", ylabel="sum_k phi_k", title="ellipticity envelope")
    # wavelet action scatter
    wa = theory.get("wavelet_action", {}).get("probes", [])
    if wa:
        axes[1].scatter([p.get("grad_gt_inf", 0) for p in wa],
                        [p.get("rel_err", 0) for p in wa], color=OKABE_ITO[4])
    axes[1].set(xlabel="s*||grad gt||_inf", ylabel="relative error", title="wavelet-action error")
    # kappa saturation
    ks = theory.get("kappa_saturation", {})
    axes[2].bar(["xi_lo", "xi_hi"], [ks.get("xi_lo", 0), ks.get("xi_hi", 0)], color=OKABE_ITO[:2])
    axes[2].set(title="kappa saturation", ylabel="|xi| (rad/px)")
    fig.suptitle("fig10 — theory checks")
    return save_figure(fig, "fig10_theory_checks", fig_dir, seed)


def fig11_training_curves(histories, fig_dir, seed=None):
    set_style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for i, (name, hist) in enumerate(histories.items()):
        if not isinstance(hist, list):
            continue
        ep = [h["epoch"] for h in hist]
        axes[0].plot(ep, [h.get("train_loss", np.nan) for h in hist], color=OKABE_ITO[i % len(OKABE_ITO)], label=name, alpha=0.8)
        axes[1].plot(ep, [h.get("val_auprc", np.nan) for h in hist], color=OKABE_ITO[i % len(OKABE_ITO)], label=name, alpha=0.8)
    axes[0].set(xlabel="epoch", ylabel="train loss", title="training loss")
    axes[1].set(xlabel="epoch", ylabel="val pixel AUPRC", title="validation AUPRC (early stopping)")
    for ax in axes:
        ax.legend(fontsize=6); ax.grid(alpha=0.3)
    fig.suptitle("fig11 — training curves")
    return save_figure(fig, "fig11_training_curves", fig_dir, seed)


def fig12_capacity_sweep(cap_rows, fig_dir, seed=None):
    set_style()
    if not cap_rows:
        return {}
    caps = sorted({r["capacity"] for r in cap_rows})
    fig, ax = plt.subplots(figsize=(6, 3.8))
    for i, name in enumerate(("M0", "M4")):
        ys = [next((r["test_pixel_auroc"] for r in cap_rows
                    if r["capacity"] == c and r["model"] == name), np.nan) for c in caps]
        ax.plot(caps, ys, marker="o", label=name, color=OKABE_ITO[2 if i == 0 else 5])
    ax.set(xlabel="CNN capacity", ylabel="test pixel AUROC", title="does the PDO advantage shrink with CNN size?")
    ax.legend(); ax.grid(alpha=0.3)
    fig.suptitle("fig12 — capacity sweep")
    return save_figure(fig, "fig12_capacity_sweep", fig_dir, seed)


def generate_all_figures(out_root, figures_dir, seed=None, dataset=None, model=None, device=None):
    """Generate all 12 figures from produced artifacts. Returns paths dict."""
    from pdo_lesion.utils.io import read_json
    out = Path(out_root)
    paths: Dict[str, Any] = {}
    if dataset is not None:
        paths["fig01"] = fig01_dataset_samples(dataset, figures_dir, seed=seed)
    if model is not None and dataset is not None:
        paths["fig02"] = fig02_pipeline_walkthrough(model, dataset, device, figures_dir, seed=seed)
        paths["fig03"] = fig03_symbol_envelope(model, dataset, device, figures_dir, seed=seed)
    metrics_path = out / "metrics.json"
    if metrics_path.is_file():
        rows = read_json(metrics_path)
        paths["fig04"] = fig04_main_results(rows, figures_dir, seed)
    apath = out / "analyses" / "all_analyses.json"
    if apath.is_file():
        A = read_json(apath)
        paths["fig05"] = fig05_interventions(A, figures_dir, seed)
        paths["fig06"] = fig06_decomposition(A, figures_dir, seed)
        paths["fig07"] = fig07_gain_statistics(A, figures_dir, seed)
        paths["fig08"] = fig08_coherence(A, figures_dir, seed)
        paths["fig09"] = fig09_aggregation(A, figures_dir, seed)
    hp = out / "training_histories.json"
    if hp.is_file():
        paths["fig11"] = fig11_training_curves(read_json(hp), figures_dir, seed)
    cp = out / "capacity_sweep.json"
    if cp.is_file():
        paths["fig12"] = fig12_capacity_sweep(read_json(cp), figures_dir, seed)
    return paths
