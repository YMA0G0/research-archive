"""Evaluation package for the PDO-lesion pilot."""
from pdo_lesion.eval.metrics import (
    dice_at_threshold,
    image_level_auroc,
    pixel_auroc_auprc,
    stratify_by_radius,
)

__all__ = ["pixel_auroc_auprc", "dice_at_threshold", "image_level_auroc", "stratify_by_radius"]
