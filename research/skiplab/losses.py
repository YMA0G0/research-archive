"""
losses.py -- baseline Dice+BCE and the Step-0 confound-control reweighting.

The reweighted loss exists as a CONFOUND CONTROL, not as a proposed fix. If
removing the small-lesion failure is achievable purely by changing the loss
weighting, then the failure being measured in Step 3/4 is a loss-weighting
artefact, not a property of the encoder/skip interface. The pilot's stop
criterion depends on being able to see that happen, so the control must be a
plausible reweighting rather than a strawman.

THREE DEFECTS WERE FOUND HERE AND FIXED (see FocalTverskyLoss / inverse_size_weight):
  1. the focal exponent was applied as (1-TI) * TI**gamma instead of (1-TI)**gamma;
  2. the per-sample size weight was reduced to a single scalar AFTER .mean();
  3. the class docstring asserted the opposite of what alpha/beta do in the code.
The first two made the control arm train to TP = 0.00, FP = 55305 px/slice.
tests/test_losses_tversky.py pins all three.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def soft_dice_loss(logits: torch.Tensor, target: torch.Tensor,
                   eps: float = 1.0) -> torch.Tensor:
    """Per-sample soft Dice, computed only over slices that contain a lesion.

    Two defects made the previous batch-averaged form collapse on this data.

    1. Averaging over the batch dim counted lesion-free slices. On
       BrainMetShare 88% of training batches contain no lesion at all, and
       for those `1 - dice -> 1.0` with essentially no gradient, so they
       dominated the mean and drove the optimum to the all-background
       collapse. Slices with `target.sum() == 0` are now excluded; a batch
       of nothing but empty slices contributes exactly zero.
    2. `eps` was applied to a *batch-aggregated* numerator and denominator,
       so against BrainMetShare's 0.03% foreground it was effectively a
       constant offset: a perfect prediction plus 200 false positives still
       scored 0.83, and the term could not teach "where not to predict".
       Computing it per sample puts `eps` against that sample's own
       foreground size, so the term is sensitive to extra mass again.
       `DiceBCELoss` passes `eps=1.0` (a single voxel's worth), which is
       the standard choice and keeps the objective family unchanged.

    The objective family is unchanged -- still soft Dice on sigmoid
    probabilities, still summed with BCE by `DiceBCELoss`.
    """
    p = torch.sigmoid(logits)
    dims = (1, 2, 3)
    tp = (p * target).sum(dims)
    denom = p.sum(dims) + target.sum(dims)
    present = target.sum(dims) > 0
    if not bool(present.any()):
        return logits.sum() * 0.0
    dice = (2 * tp[present] + eps) / (denom[present] + eps)
    return (1 - dice).mean()


def bce_loss(logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    return F.binary_cross_entropy_with_logits(logits, target)


class DiceBCELoss(nn.Module):
    """Baseline objective for the `dicebce` arm."""

    def __init__(self, dice_w: float = 1.0, bce_w: float = 1.0):
        super().__init__()
        self.dice_w, self.bce_w = dice_w, bce_w

    def forward(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return self.dice_w * soft_dice_loss(logits, target) + self.bce_w * bce_loss(
            logits, target
        )


class FocalTverskyLoss(nn.Module):
    """Confound control: emphasise small lesions.

    EXPONENT CONVENTION (this was defect 1)
    ---------------------------------------
    The focal term is ``(1 - TI) ** gamma`` -- the whole bracket raised to the
    focal exponent, i.e. the published Focal Tversky Loss of Abraham & Khan
    (2019), "A Novel Loss Function for Focal Tversky Loss":

        FTL = (1 - TI) ** gamma,      TI = (TP+eps)/(TP + alpha*FP + beta*FN + eps)

    The previous implementation computed ``(1 - TI) * TI ** gamma``, a different
    function: ZERO when TI == 0 (a complete miss), peaking at 0.30268 for
    TI == 0.4286. That under-penalised the degenerate predict-everything state
    by roughly 1450x (7e-4 there versus ~1.0 for the published form), and the
    arm trained straight into it. Pinned by
    ``tests/test_losses_tversky.py::test_matches_published_reference``.

    Tversky index and the alpha/beta roles (defect 3, docstring only)
    ----------------------------------------------------------------
        TI = (TP + eps) / (TP + alpha*FP + beta*FN + eps)

    `beta` multiplies **FN**, so ``beta > alpha`` penalises false negatives MORE
    than false positives: the objective is RECALL-oriented, and that asymmetry
    is what is supposed to let tiny lesions survive. The previous docstring
    asserted the opposite ("beta > alpha tolerates false negatives"), which
    contradicts the code. The code's roles are correct and were NOT changed;
    only the prose was corrected. See
    ``test_fn_penalised_more_than_fp``.

    alpha/beta are exposed in the config so the reweighting strength is
    recorded, not buried.
    """

    def __init__(self, alpha: float = 0.3, beta: float = 0.7, gamma: float = 0.75,
                 focal: bool = True, eps: float = 1.0):
        super().__init__()
        if abs(alpha + beta - 1.0) > 1e-9:
            raise ValueError("Tversky requires alpha + beta == 1")
        self.alpha, self.beta, self.gamma, self.focal, self.eps = alpha, beta, gamma, focal, eps

    def forward(self, logits: torch.Tensor, target: torch.Tensor,
                weight: torch.Tensor | None = None) -> torch.Tensor:
        p = torch.sigmoid(logits)
        dims = (1, 2, 3)
        tp = (p * target).sum(dims)
        fp = (p * (1 - target)).sum(dims)
        fn = ((1 - p) * target).sum(dims)
        # Lesion-free slices are excluded, exactly as in soft_dice_loss, so both
        # arms of the confound control see the same slice set. Consequence: a
        # Tversky-ONLY objective has no penalty on lesion-free slices at all,
        # because they are dropped before any term is evaluated. That is why
        # the arm actually used is `TverskyBCE`.
        present = target.sum(dims) > 0
        if not bool(present.any()):
            return logits.sum() * 0.0
        tp, fp, fn = tp[present], fp[present], fn[present]
        tversky = (tp + self.eps) / (tp + self.alpha * fp + self.beta * fn + self.eps)
        # per-sample -> focal -> size weight -> ONLY THEN the mean. Defect 2 was
        # reducing first and then multiplying by weight.mean(), a single scalar
        # that could not change any sample's relative contribution.
        per_sample = (1.0 - tversky) ** self.gamma if self.focal else (1.0 - tversky)
        if weight is not None:
            # one scalar per SAMPLE. Select over `present` and normalise to mean 1
            # over exactly those samples -- normalising over the whole batch would
            # let lesion-free slices (foreground area 0, weight (0+eps)^-power)
            # set the scale.
            w = weight.reshape(weight.shape[0], -1)[:, 0][present]
            w = w / w.mean().clamp_min(1e-6)
            per_sample = per_sample * w
        return per_sample.mean()


def inverse_size_weight(target: torch.Tensor, eps: float = 4.0, power: float = 0.5) -> torch.Tensor:
    """Per-SAMPLE weight favouring small structures: w ~ (A + eps)^-power.

    Returns shape ``(B, 1, 1, 1)`` -- ONE scalar per sample, not per pixel. The
    weight is deliberately left UNNORMALISED: the consumer
    (`FocalTverskyLoss.forward`) selects the samples it averages over and
    normalises to mean 1 over exactly those. Normalising over the whole batch
    would let lesion-free slices, whose foreground area is 0 and whose weight is
    therefore (0+eps)^-power, dominate the scale.

    `power = 0` returns all ones -- the unweighted case, exactly.
    """
    dims = (1, 2, 3)
    area = target.sum(dims, keepdim=True)
    return torch.pow(area + eps, -power)


class TverskyBCE(nn.Module):
    """The confound-control objective actually used: BCE + corrected Focal Tversky.

    Identical to `DiceBCELoss` in every respect except the OVERLAP TERM: the
    per-sample soft Dice is replaced by the per-sample Focal Tversky term. Same
    bce_w, same lesion-free-slice exclusion, same summed form. That isolation is
    the entire point -- the arm must differ from `dicebce` ONLY in the term meant
    to be sensitive to lesion size, so any change in small-lesion behaviour is
    attributable to the reweighting and nothing else.

    The BCE term is not decoration. The `present` mask removes lesion-free
    slices from the overlap term, so with a Tversky-only objective nothing
    penalises flooding those slices with foreground. Measured on the failed
    run, that is exactly what happened: TP = 0.00, FP = 55305 px/slice,
    FN = 30.95 px/slice. BCE supplies the missing lesion-free-slice pressure.
    """

    def __init__(self, alpha: float = 0.3, beta: float = 0.7, gamma: float = 0.75,
                 focal: bool = True, bce_w: float = 1.0, tversky_w: float = 1.0):
        super().__init__()
        self.tversky = FocalTverskyLoss(alpha, beta, gamma, focal)
        self.bce_w, self.tversky_w = bce_w, tversky_w

    def forward(self, logits, target, weight=None):
        t = self.tversky(logits, target, weight=weight)
        b = bce_loss(logits, target)
        return self.tversky_w * t + self.bce_w * b


def build_loss(name: str, cfg: dict) -> nn.Module:
    name = name.lower()
    if name in ("dicebce", "dice_bce", "baseline"):
        return DiceBCELoss(cfg.get("dice_w", 1.0), cfg.get("bce_w", 1.0))
    if name in ("tversky", "focal_tversky", "reweighted"):
        return FocalTverskyLoss(
            alpha=cfg.get("alpha", 0.3),
            beta=cfg.get("beta", 0.7),
            gamma=cfg.get("gamma", 0.75),
            focal=bool(cfg.get("focal", True)),
        )
    if name in ("tversky_bce", "focal_tversky_bce"):
        return TverskyBCE(
            alpha=cfg.get("alpha", 0.3),
            beta=cfg.get("beta", 0.7),
            gamma=cfg.get("gamma", 0.75),
            focal=bool(cfg.get("focal", True)),
            bce_w=cfg.get("bce_w", 1.0),
            tversky_w=cfg.get("tversky_w", 1.0),
        )
    raise ValueError(f"unknown loss '{name}'")