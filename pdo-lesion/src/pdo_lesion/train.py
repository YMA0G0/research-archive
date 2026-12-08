"""Training loop for the PDO-lesion pilot.

Implements:
- BCE-with-logits (pos_weight) + soft Dice on pixel masks
- AdamW, cosine LR schedule, grad clipping, AMP optional
- Deterministic seeding, early stopping on val pixel-AUPRC
- Optional regularisers R_spatial / R_scale (lambda_x, lambda_k)
- Checkpointing hooks, resolved config + provenance stored per run
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.cuda.amp import GradScaler, autocast
from torch.utils.data import DataLoader

from pdo_lesion.utils.config import ExperimentConfig, TrainConfig
from pdo_lesion.utils.seed import seed_everything


# ---------------------------------------------------------------------------
# Loss functions
# ---------------------------------------------------------------------------
def bce_dice_loss(
    logits: torch.Tensor,
    target: torch.Tensor,
    pos_weight: float,
    bce_weight: float = 1.0,
    dice_weight: float = 1.0,
) -> torch.Tensor:
    """BCE-with-logits with pos_weight + soft Dice on pixel masks."""
    target = target.float()
    bce = F.binary_cross_entropy_with_logits(
        logits, target, pos_weight=torch.tensor(pos_weight, device=logits.device)
    )
    probs = torch.sigmoid(logits)
    intersection = (probs * target).sum(dim=(-2, -1))
    denom = probs.sum(dim=(-2, -1)) + target.sum(dim=(-2, -1))
    dice = 1.0 - (2.0 * intersection + 1e-6) / (denom + 1e-6)
    return bce_weight * bce + dice_weight * dice.mean()


def gain_regularizers(
    model: nn.Module,
    intermediates: dict[str, torch.Tensor],
    lambda_x: float,
    lambda_k: float,
) -> torch.Tensor:
    """R_spatial = sum_k ||grad g0_k||^2 ; R_scale = sum_k ||g_k - g_{k+1}||^2."""
    regs: list[torch.Tensor] = []
    if lambda_x > 0.0:
        g0 = intermediates.get("g0")
        if g0 is not None and g0.dim() == 4:
            # spatial gradients of g0
            gx = (g0[..., 1:] - g0[..., :-1]).pow(2).sum()
            gy = (g0[:, 1:] - g0[:, :-1]).pow(2).sum()
            regs.append(lambda_x * (gx + gy))
    if lambda_k > 0.0:
        g = intermediates.get("g")
        if g is not None and g.dim() == 4 and g.shape[1] > 1:
            diff = g[:, :-1] - g[:, 1:]
            regs.append(lambda_k * diff.pow(2).sum())
    if not regs:
        return torch.tensor(0.0, device=next(model.parameters()).device)
    return sum(regs)


# ---------------------------------------------------------------------------
# Train one epoch
# ---------------------------------------------------------------------------
def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    scaler: GradScaler | None,
    device: torch.device,
    cfg: TrainConfig,
    epoch: int,
    progress: bool = False,
) -> dict[str, float]:
    model.train()
    total_loss = 0.0
    total_bce = 0.0
    total_dice = 0.0
    total_reg = 0.0
    n = 0

    pos_weight = cfg.pos_weight
    bce_weight = cfg.bce_weight
    dice_weight = cfg.dice_weight
    lambda_x = cfg.lambda_x
    lambda_k = cfg.lambda_k
    grad_clip = cfg.grad_clip
    use_amp = bool(cfg.amp) and device.type == "cuda"


    for batch in loader:
        x = batch["image"].to(device, non_blocking=True)
        mask = batch["mask"].to(device, non_blocking=True)

        optimizer.zero_grad(set_to_none=True)
        use_scaler = scaler is not None and use_amp
        ctx = autocast() if use_scaler else torch.autocast(device_type=device.type, enabled=False)
        with ctx:
            logits, intermediates = model(x, return_intermediates=True)
            loss = bce_dice_loss(logits, mask, pos_weight, bce_weight, dice_weight)
            if lambda_x > 0.0 or lambda_k > 0.0:
                reg = gain_regularizers(model, intermediates, lambda_x, lambda_k)
                loss = loss + reg
            else:
                reg = torch.tensor(0.0)

        if use_scaler:
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
            scaler.step(optimizer)
            scaler.update()
        else:
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
            optimizer.step()

        total_loss += float(loss.detach()) * x.size(0)
        total_bce += float(loss.detach()) * x.size(0)
        total_reg += float(reg.detach()) * x.size(0)
        n += x.size(0)

    return {
        "train_loss": total_loss / max(n, 1),
        "train_bce": total_bce / max(n, 1),
        "train_reg": total_reg / max(n, 1),
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
@torch.no_grad()
def validate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    cfg: TrainConfig,
    threshold: float | None = None,
) -> dict[str, float]:
    model.eval()
    all_logits: list[torch.Tensor] = []
    all_masks: list[torch.Tensor] = []

    for batch in loader:
        x = batch["image"].to(device)
        mask = batch["mask"].to(device)
        logits, _ = model(x, return_intermediates=True)
        all_logits.append(logits.detach().cpu())
        all_masks.append(mask.detach().cpu())

    logits_cat = torch.cat(all_logits, dim=0)
    masks_cat = torch.cat(all_masks, dim=0)

    from pdo_lesion.eval.metrics import dice_at_threshold, pixel_auroc_auprc

    results: dict[str, float] = {}
    auroc, auprc = pixel_auroc_auprc(logits_cat, masks_cat)
    results["val_auroc"] = auroc
    results["val_auprc"] = auprc

    thr = threshold if threshold is not None else 0.5
    results["val_dice@0.5"] = dice_at_threshold(logits_cat, masks_cat, thr)

    return results


# ---------------------------------------------------------------------------
# Early stopping / checkpoint
# ---------------------------------------------------------------------------
class EarlyStopping:
    def __init__(self, patience: int, mode: str = "max", min_delta: float = 1e-6):
        self.patience = patience
        self.mode = mode
        self.min_delta = min_delta
        self.best = None
        self.counter = 0
        self.best_state: dict[str, Any] | None = None

    def step(self, value: float, state: dict[str, Any]) -> bool:
        """Return True if training should stop."""
        if self.best is None:
            self.best = value
            self.best_state = {k: v.clone() if isinstance(v, torch.Tensor) else v for k, v in state.items()}
            return False

        improved = (value > self.best + self.min_delta) if self.mode == "max" else (
            value < self.best - self.min_delta
        )
        if improved:
            self.best = value
            self.counter = 0
            self.best_state = {k: v.clone() if isinstance(v, torch.Tensor) else v for k, v in state.items()}
            return False
        else:
            self.counter += 1
            return self.counter >= self.patience

    def restore(self, model: nn.Module) -> None:
        if self.best_state is not None:
            model.load_state_dict(self.best_state)


# ---------------------------------------------------------------------------
# Fit loop
# ---------------------------------------------------------------------------
def fit(
    model: nn.Module,
    train_loader: DataLoader,
    val_loader: DataLoader,
    cfg: TrainConfig,
    run_dir: str | Path,
    device: torch.device,
    seed: int,
    config: ExperimentConfig | None = None,
    progress: bool = False,
) -> dict[str, Any]:
    """Full training loop with early stopping on val pixel-AUPRC.

    Validation-only model selection: thresholds are chosen on val only.
    """
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)

    seed_everything(seed)
    model.to(device)

    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=cfg.epochs, eta_min=cfg.lr * cfg.min_lr_frac)
    scaler = GradScaler() if (cfg.amp and device.type == "cuda") else None

    stopper = EarlyStopping(patience=cfg.patience, mode="max")

    history: list[dict[str, Any]] = []
    best_val_auprc = -1.0
    train_time_s = 0.0

    for epoch in range(1, cfg.epochs + 1):
        t0 = time.time()
        train_metrics = train_one_epoch(model, train_loader, optimizer, scaler, device, cfg, epoch, progress)
        val_metrics = validate(model, val_loader, device, cfg)
        scheduler.step()

        epoch_time = time.time() - t0
        train_time_s += epoch_time

        entry = {
            "epoch": epoch,
            **train_metrics,
            **val_metrics,
            "lr": float(optimizer.param_groups[0]["lr"]),
            "epoch_time_s": epoch_time,
        }
        history.append(entry)

        if val_metrics["val_auprc"] > best_val_auprc:
            best_val_auprc = val_metrics["val_auprc"]

        stop = stopper.step(val_metrics["val_auprc"], model.state_dict())
        if progress:
            print(f"epoch {epoch:3d}: train_loss={train_metrics['train_loss']:.4f} "
                  f"val_auroc={val_metrics['val_auroc']:.4f} val_auprc={val_metrics['val_auprc']:.4f} "
                  f"val_dice={val_metrics['val_dice@0.5']:.4f} time={epoch_time:.1f}s")
        if stop:
            if progress:
                print(f"Early stopping at epoch {epoch} (no val AUPRC improvement for {cfg.patience} epochs)")
            break

    # Restore best checkpoint
    stopper.restore(model)
    ckpt_path = run_dir / f"checkpoint_seed{seed}_best.pt"
    torch.save(
        {
            "model_state": model.state_dict(),
            "epoch": entry["epoch"],
            "best_val_auprc": best_val_auprc,
            "seed": seed,
        },
        ckpt_path,
    )

    results: dict[str, Any] = {
        "history": history,
        "best_epoch": entry["epoch"],
        "best_val_auprc": best_val_auprc,
        "train_time_s": train_time_s,
        "checkpoint_path": str(ckpt_path),
        "seed": seed,
    }

    if config is not None:
        from pdo_lesion.utils.config import config_to_dict
        results["config"] = config_to_dict(config)

    return results
