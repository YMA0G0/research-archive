"""Pixel-level metrics for the PDO-lesion pilot: AUROC, AUPRC, Dice at threshold."""
from __future__ import annotations

import numpy as np
import torch
from sklearn.metrics import average_precision_score, roc_auc_score


@torch.no_grad()
def pixel_auroc_auprc(logits: torch.Tensor, masks: torch.Tensor) -> tuple[float, float]:
    """Pixel-level AUROC and AUPRC across the whole batch.

    Parameters
    ----------
    logits : (B, 1, H, W) or (B, H, W) raw logits.
    masks : same shape, binary in {0, 1}.

    Returns
    -------
    (auroc, auprc) as floats.
    """
    logits = logits.detach().cpu().flatten().numpy()
    masks = masks.detach().cpu().flatten().numpy().astype(np.int64)
    probs = 1.0 / (1.0 + np.exp(-logits))
    auroc = float(roc_auc_score(masks, probs))
    auprc = float(average_precision_score(masks, probs))
    return auroc, auprc


@torch.no_grad()
def dice_at_threshold(
    logits: torch.Tensor, masks: torch.Tensor, threshold: float = 0.5
) -> float:
    """Soft Dice coefficient at a given probability threshold."""
    probs = torch.sigmoid(logits)
    pred = (probs >= threshold).float()
    target = masks.float()
    intersection = (pred * target).sum()
    denom = pred.sum() + target.sum()
    if denom == 0:
        return 1.0 if intersection == 0 else 0.0
    return float((2.0 * intersection + 1e-6) / (denom + 1e-6))


@torch.no_grad()
def image_level_auroc(logits: torch.Tensor, labels: torch.Tensor) -> float:
    """Image-level AUROC using max-pooled logit as the image score."""
    scores = logits.detach().cpu().flatten().numpy()
    lab = labels.detach().cpu().flatten().numpy().astype(np.int64)
    if lab.min() == lab.max():
        return float("nan")
    return float(roc_auc_score(lab, scores))


# ---------------------------------------------------------------------------
# Stratified metrics
# ---------------------------------------------------------------------------
@torch.no_grad()
def stratify_by_radius(
    logits: torch.Tensor,
    masks: torch.Tensor,
    radius_bins: tuple[float, ...],
    sample_radii: torch.Tensor,
) -> dict[str, dict[str, float]]:
    """Per-bin pixel AUROC/AUPRC stratified by lesion radius bins.

    Parameters
    ----------
    logits : (B, 1, H, W)
    masks : (B, 1, H, W)
    radius_bins : tuple of bin edges
    sample_radii : (B, max_lesions) per-sample max radius
    """

    results: dict[str, dict[str, float]] = {}
    B = logits.shape[0]
    for i in range(len(radius_bins) - 1):
        lo, hi = radius_bins[i], radius_bins[i + 1]
        # find samples whose max lesion radius falls in [lo, hi)
        idx = []
        for b in range(B):
            r = sample_radii[b]
            valid = r[r > 0]
            if valid.numel() == 0:
                continue
            rmax = valid.max().item()
            if lo <= rmax < hi:
                idx.append(b)
        if len(idx) == 0:
            results[f"radius[{lo},{hi})"] = {"auroc": float("nan"), "auprc": float("nan"), "n": 0}
            continue
        lg = logits[idx].detach().cpu().flatten().numpy()
        mk = masks[idx].detach().cpu().flatten().numpy().astype(np.int64)
        probs = 1.0 / (1.0 + np.exp(-lg))
        try:
            auroc = float(roc_auc_score(mk, probs))
        except ValueError:
            auroc = float("nan")
        try:
            auprc = float(average_precision_score(mk, probs))
        except ValueError:
            auprc = float("nan")
        results[f"radius[{lo},{hi})"] = {"auroc": auroc, "auprc": auprc, "n": len(idx)}
    return results


__all__ = [
    "pixel_auroc_auprc",
    "dice_at_threshold",
    "image_level_auroc",
    "stratify_by_radius",
]
