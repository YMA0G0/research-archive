"""CNN-vs-PDO separation analyses (brief section 4).

Each analysis function produces machine-readable numbers (JSON) and the
numeric data needed for its figure.  No analysis retrains M0; the leakage
probe (B) trains only a 1x1 linear probe on frozen CNN features.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from pdo_lesion.eval.metrics import pixel_auroc_auprc, dice_at_threshold
from pdo_lesion.utils.io import write_json


def _collect(model, loader, device, max_batches: Optional[int] = None,
             return_intermediates: bool = False):
    """Collect logits/masks/labels/metadata (+intermediates) from a loader."""
    model.eval()
    logits_l, masks_l, labels_l = [], [], []
    radii_l, cnrs_l, dtypes_l, dmask_l = [], [], [], []
    inter_l: List[Dict[str, Any]] = []
    with torch.no_grad():
        for bi, batch in enumerate(loader):
            x = batch["image"].to(device)
            if return_intermediates:
                lg, inter = model(x, return_intermediates=True)
                inter_l.append({k: v.detach().cpu() for k, v in inter.items()
                                if isinstance(v, torch.Tensor)})
            else:
                lg = model(x)
            logits_l.append(lg.detach().cpu())
            masks_l.append(batch["mask"].detach().cpu())
            labels_l.append(batch["label"].detach().cpu())
            radii_l.append(batch["radius"].detach().cpu())
            cnrs_l.append(batch["cnr"].detach().cpu())
            dtypes_l.append(batch["distractor_type"].detach().cpu())
            dmask_l.append(batch["distractor_mask"].detach().cpu())
            if max_batches and bi + 1 >= max_batches:
                break
    out = {
        "logits": torch.cat(logits_l, 0),
        "masks": torch.cat(masks_l, 0),
        "labels": torch.cat(labels_l, 0),
        "radii": torch.cat(radii_l, 0),
        "cnrs": torch.cat(cnrs_l, 0),
        "distractor_type": torch.cat(dtypes_l, 0),
        "distractor_mask": torch.cat(dmask_l, 0),
    }
    if inter_l:
        out["intermediates"] = {
            k: torch.cat([d[k] for d in inter_l], 0) for k in inter_l[0]
        }
    return out


def _metrics(logits, masks) -> Dict[str, float]:
    auroc, auprc = pixel_auroc_auprc(logits, masks)
    return {"auroc": auroc, "auprc": auprc, "dice@0.5": dice_at_threshold(logits, masks, 0.5)}


# ---------------------------------------------------------------------------
# (A) Test-time interventions on trained M0 (no retraining)
# ---------------------------------------------------------------------------
def intervention_analysis(model, loader, device, threshold=None, out_dir=None,
                          max_batches: Optional[int] = 8) -> Dict[str, Any]:
    """Test-time interventions A: kill/mean/swap/shuffle gains; zero CNN input."""
    from pdo_lesion.ops.aggregate import aggregate
    from pdo_lesion.ops.wavelets import build_wavelet_bank, wavelet_coeffs
    from pdo_lesion.ops.pdo import pdo_apply_from_basis

    data = _collect(model, loader, device, max_batches=max_batches, return_intermediates=True)
    inter = data["intermediates"]
    masks = data["masks"]
    gt = inter["gt"]
    B = masks.shape[0]

    baseline = _metrics(data["logits"], masks)
    results: Dict[str, Any] = {"baseline": baseline, "interventions": {}}

    def eval_gt(new_gt, name):
        # Recompute the full pipeline with overridden gains (no gradient, no retraining)
        H, W = masks.shape[-2:]
        x = torch.zeros(B, 1, H, W)  # reconstruct not needed: use operator directly below
        # use model forward with gt_override on a dummy input? We need actual x.
        return new_gt

    # We need the original images for re-forwarding; collect them too.
    xs = []
    with torch.no_grad():
        for bi, batch in enumerate(loader):
            xs.append(batch["image"].to(device))
            if max_batches and bi + 1 >= max_batches:
                break
    x_all = torch.cat(xs, 0)

    def score_with_gt(new_gt):
        with torch.no_grad():
            lg = model(x_all, gt_override=new_gt, return_intermediates=False)
        m = _metrics(lg, masks)
        m["delta_auroc"] = m["auroc"] - baseline["auroc"]
        return m

    # 1. kill spatial gains: gt -> 1
    results["interventions"]["kill_gains"] = score_with_gt(torch.ones_like(gt))

    # 2. replace gt by its spatial mean per band
    mean_gt = gt.mean(dim=(-2, -1), keepdim=True).expand_as(gt)
    results["interventions"]["spatial_mean"] = score_with_gt(mean_gt)

    # 3. swap gt from a different random image (permutation)
    perm = torch.randperm(B)
    results["interventions"]["swap_other_image"] = score_with_gt(gt[perm])

    # 4. spatial shuffle of gt (within each image and band), preserving spatial mean
    shuffled = torch.empty_like(gt)
    g = torch.Generator().manual_seed(7)
    for b in range(B):
        for k in range(gt.shape[1]):
            flat = gt[b, k].flatten()
            sh = flat[torch.randperm(flat.numel(), generator=g)]
            shuffled[b, k] = sh.reshape(gt.shape[-2:])
    results["interventions"]["spatial_shuffle"] = score_with_gt(shuffled)

    # 5. rotate gt by 90 degrees
    results["interventions"]["rotate90"] = score_with_gt(torch.rot90(gt, k=1, dims=(-2, -1)).contiguous())

    # 6. zero the CNN input (noise-only / blank conditioning image)
    with torch.no_grad():
        blank = torch.zeros_like(x_all)
        lg = model(x_all, q=blank, return_intermediates=False)
    m = _metrics(lg, masks)
    m["delta_auroc"] = m["auroc"] - baseline["auroc"]
    results["interventions"]["zero_cnn_input"] = m

    results["conclusion"] = (
        "A large drop under swap/shuffle but not under mean-replacement indicates "
        "position-specific PDO gain information; no drop indicates a decorative PDO."
    )
    if out_dir:
        write_json(Path(out_dir) / "interventions.json", results)
    return results


# ---------------------------------------------------------------------------
# (B) Leakage probe: freeze CNN features, train only a linear 1x1 probe
# ---------------------------------------------------------------------------
def leakage_probe(model, train_loader, val_loader, test_loader, device, out_dir=None,
                  max_batches: Optional[int] = 12) -> Dict[str, Any]:
    """Freeze trained CNN features; fit only a linear 1x1 probe to lesion masks.

    We use a 1x1 conv implemented as linear logistic regression on flattened
    (pixel x feature) pairs; the CNN trunk is never updated.
    """
    from pdo_lesion.eval.metrics import pixel_auroc_auprc

    def features_and_masks(loader):
        feats, masks = [], []
        with torch.no_grad():
            for bi, batch in enumerate(loader):
                x = batch["image"].to(device)
                f = model.cnn_features(x).detach().cpu()
                mk = batch["mask"].detach().cpu()
                feats.append(f)
                masks.append(mk)
                if max_batches and bi + 1 >= max_batches:
                    break
        return torch.cat(feats, 0), torch.cat(masks, 0)

    f_tr, m_tr = features_and_masks(train_loader)
    f_va, m_va = features_and_masks(val_loader)
    f_te, m_te = features_and_masks(test_loader)

    def to_xy(f, m):
        # f: (B,C,H,W), m: (B,1,H,W)
        C = f.shape[1]
        x = f.permute(0, 2, 3, 1).reshape(-1, C).numpy()
        y = m.reshape(-1).numpy().astype(int)
        return x, y

    Xtr, ytr = to_xy(f_tr, m_tr)
    Xva, yva = to_xy(f_va, m_va)
    Xte, yte = to_xy(f_te, m_te)

    # Subsample pixels to keep the probe fast and balanced
    rng = np.random.default_rng(7)
    n_pos = min(int(ytr.sum()), 20000)
    n_neg = min(int((ytr == 0).sum()), 20000)
    pos_idx = rng.choice(np.where(ytr == 1)[0], n_pos, replace=False)
    neg_idx = rng.choice(np.where(ytr == 0)[0], n_neg, replace=False)
    sel = np.concatenate([pos_idx, neg_idx])
    clf = LogisticRegression(max_iter=300, C=1.0, solver="lbfgs")
    clf.fit(Xtr[sel], ytr[sel])

    p_va = clf.predict_proba(Xva)[:, 1]
    p_te = clf.predict_proba(Xte)[:, 1]
    probe_val_auc = float(roc_auc_score(yva, p_va))
    probe_test_auc = float(roc_auc_score(yte, p_te))

    # M0 test AUROC on the same subset
    with torch.no_grad():
        m0_logits = []
        mte = []
        for bi, batch in enumerate(test_loader):
            x = batch["image"].to(device)
            m0_logits.append(model(x).cpu())
            mte.append(batch["mask"])
            if max_batches and bi + 1 >= max_batches:
                break
    m0_auroc, m0_auprc = pixel_auroc_auprc(torch.cat(m0_logits), torch.cat(mte))

    result = {
        "probe_val_auroc": probe_val_auc,
        "probe_test_auroc": probe_test_auc,
        "m0_test_auroc": m0_auroc,
        "m0_test_auprc": m0_auprc,
        "probe_fraction_of_m0": probe_test_auc / m0_auroc if m0_auroc > 0 else float("nan"),
        "probe_matches_m0": bool(probe_test_auc >= 0.95 * m0_auroc),
        "interpretation": (
            "If the frozen-CNN 1x1 probe nearly matches M0, the CNN is doing the "
            "detection and the PDO adds little (negative result for the PDO)."
        ),
    }
    if out_dir:
        write_json(Path(out_dir) / "leakage_probe.json", result)
    return result


# ---------------------------------------------------------------------------
# (C) Contribution decomposition across models by lesion radius
# ---------------------------------------------------------------------------
def decomposition_table(models: Dict[str, Any], test_loader, device,
                        radius_bins=(0.0, 4.0, 8.0, 12.0, 20.0, 25.0),
                        out_dir=None, max_batches=None) -> Dict[str, Any]:
    """Side-by-side metrics by radius for M1/M2/M3/M4/M0."""
    from pdo_lesion.eval.metrics import stratify_by_radius
    table: Dict[str, Any] = {}
    for name, model in models.items():
        data = _collect(model, test_loader, device, max_batches=max_batches)
        overall = _metrics(data["logits"], data["masks"])
        strat = stratify_by_radius(data["logits"], data["masks"],
                                   tuple(radius_bins), data["radii"].max(dim=1)[0])
        table[name] = {"overall": overall, "by_radius": strat,
                       "params": model.parameter_count()}
    result = {"models": table, "radius_bins": list(radius_bins)}
    if out_dir:
        write_json(Path(out_dir) / "decomposition.json", result)
    return result


# ---------------------------------------------------------------------------
# (D) Gain behaviour statistics
# ---------------------------------------------------------------------------
def gain_statistics(model, loader, device, out_dir=None,
                    max_batches: Optional[int] = 8) -> Dict[str, Any]:
    """Histograms, std, region means, and correlations of gt_k."""
    data = _collect(model, loader, device, max_batches=max_batches, return_intermediates=True)
    gt = data["intermediates"]["gt"]
    masks = data["masks"]
    dmasks = data["distractor_mask"]
    # local mean intensity per sample (blur proxy via avg pool)
    imgs = torch.cat([b["image"] for b in []] or []) if False else None
    xs = []
    with torch.no_grad():
        for bi, batch in enumerate(loader):
            xs.append(batch["image"])
            if max_batches and bi + 1 >= max_batches:
                break
    images = torch.cat(xs, 0)
    local_mean = F.avg_pool2d(images, kernel_size=9, stride=1, padding=4)

    K = gt.shape[1]
    bands = []
    for k in range(K):
        g = gt[:, k]
        les = g[masks[:, 0] > 0.5]
        bg = g[(masks[:, 0] < 0.5) & (dmasks[:, 0] < 0.5)]
        dis = g[dmasks[:, 0] > 0.5]
        # correlations
        gv = g.flatten().double()
        lv = local_mean[:, 0].flatten().double()
        if gv.std() > 0 and lv.std() > 0:
            corr_int = float(torch.corrcoef(torch.stack([gv, lv]))[0, 1])
        else:
            corr_int = float("nan")
        mv = masks[:, 0].flatten().double()
        corr_les = float(torch.corrcoef(torch.stack([gv, mv]))[0, 1]) if gv.std() > 0 else float("nan")
        bands.append({
            "band": k + 1,
            "mean": float(g.mean()),
            "std": float(g.std()),
            "mean_inside_lesion": float(les.mean()) if les.numel() else float("nan"),
            "mean_background": float(bg.mean()) if bg.numel() else float("nan"),
            "mean_distractor": float(dis.mean()) if dis.numel() else float("nan"),
            "corr_with_local_intensity": corr_int,
            "corr_with_lesion_mask": corr_les,
            "hist_values": g.flatten()[:: max(1, g.numel() // 512)].tolist(),
        })
    result = {"bands": bands,
              "interpretation": "Gains should correlate with lesion masks more than with raw local intensity/bias."}
    if out_dir:
        write_json(Path(out_dir) / "gain_statistics.json", result)
    return result


# ---------------------------------------------------------------------------
# (E) Coherence test on distractor types (b) vs (c)
# ---------------------------------------------------------------------------
def coherence_test(models: Dict[str, Any], loader, device, out_dir=None,
                   max_batches: Optional[int] = 8) -> Dict[str, Any]:
    """FPR on distractor (b) vs recall on (c) for M0-adaptive, M0-fixed, M1."""
    result: Dict[str, Any] = {}
    for name, model in models.items():
        data = _collect(model, loader, device, max_batches=max_batches)
        probs = torch.sigmoid(data["logits"])
        dmasks = data["distractor_mask"][:, 0]  # (B,H,W)
        dtypes = data["distractor_type"]
        type_b = [d for d in dtypes.unique().tolist() if d == 2]
        type_c = [d for d in dtypes.unique().tolist() if d == 3]
        # FPR on type-b distractor pixels: fraction with prob > 0.5
        fpr_b = float("nan")
        recall_c = float("nan")
        if type_b:
            has_b = (dtypes == 2).any(dim=1)  # (B,)
            sel_b = (dmasks > 0.5) & has_b[:, None, None]
            if sel_b.any():
                fpr_b = float((probs[:, 0][sel_b] > 0.5).float().mean())
        if type_c:
            has_c = (dtypes == 3).any(dim=1)
            sel_c = (dmasks > 0.5) & has_c[:, None, None]
            if sel_c.any():
                recall_c = float((probs[:, 0][sel_c] > 0.5).float().mean())
        overall = _metrics(data["logits"], data["masks"])
        result[name] = {"fpr_type_b": fpr_b, "recall_type_c": recall_c,
                        "coherence_gap": recall_c - fpr_b if np.isfinite(recall_c) and np.isfinite(fpr_b) else float("nan"),
                        **overall}
    if out_dir:
        write_json(Path(out_dir) / "coherence.json", result)
    return result


# ---------------------------------------------------------------------------
# (F) Aggregation test incl. cancellation demo
# ---------------------------------------------------------------------------
def aggregation_test(model, loader, device, out_dir=None,
                     max_batches: Optional[int] = 8) -> Dict[str, Any]:
    """Compare lp / max / linear_sum on the same wavelet coefficients + cancellation demo."""
    from pdo_lesion.ops.aggregate import aggregate
    data = _collect(model, loader, device, max_batches=max_batches, return_intermediates=True)
    W = data["intermediates"]["wavelet_coeffs"]
    masks = data["masks"]
    modes = {}
    for mode in ("lp", "max", "linear_sum"):
        S = aggregate(W, mode=mode, p=2.0)
        modes[mode] = _metrics(S, masks)

    # Cancellation demo: opposite-sign coefficients across scales
    demo = torch.zeros(1, 2, 8, 8)
    demo[0, 0] = 1.0
    demo[0, 1] = -1.0
    cancel = {
        "lp": float(aggregate(demo, "lp").mean()),
        "max": float(aggregate(demo, "max").mean()),
        "linear_sum": float(aggregate(demo, "linear_sum").mean()),
    }
    result = {"modes": modes, "cancellation_demo": cancel,
              "interpretation": "linear_sum cancels opposite-sign responses; lp/max do not."}
    if out_dir:
        write_json(Path(out_dir) / "aggregation.json", result)
    return result


def run_all_analyses(models: Dict[str, Any], train_loader, val_loader, test_loader,
                     device, out_dir, max_batches: Optional[int] = 8) -> Dict[str, Any]:
    """Run analyses A-F and write numeric outputs under ``out_dir``."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    m0 = models["M0"]
    results = {}
    results["A_interventions"] = intervention_analysis(m0, test_loader, device, out_dir=out, max_batches=max_batches)
    results["B_leakage_probe"] = leakage_probe(m0, train_loader, val_loader, test_loader, device, out_dir=out, max_batches=max_batches)
    results["C_decomposition"] = decomposition_table(models, test_loader, device, out_dir=out, max_batches=max_batches)
    results["D_gain_statistics"] = gain_statistics(m0, test_loader, device, out_dir=out, max_batches=max_batches)
    results["E_coherence"] = coherence_test(models, test_loader, device, out_dir=out, max_batches=max_batches)
    results["F_aggregation"] = aggregation_test(m0, test_loader, device, out_dir=out, max_batches=max_batches)
    write_json(out / "all_analyses.json", results)
    return results
