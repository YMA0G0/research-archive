"""Command-line entry point for the PDO-lesion pilot.

Usage:
    python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2
    python -m pdo_lesion.run --config configs/quick.yaml --quick
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from pdo_lesion.data.synthetic import SyntheticDataset, collate_synthetic
from pdo_lesion.models import M4, build_model
from pdo_lesion.train import fit
from pdo_lesion.utils.config import load_config, save_resolved_config
from pdo_lesion.utils.io import markdown_table, write_json
from pdo_lesion.utils.provenance import write_provenance
from pdo_lesion.utils.seed import resolve_device, seed_everything


def _make_loaders(
    cfg, split: str, batch_size: int, num_workers: int, seed: int
) -> DataLoader:
    ds = SyntheticDataset(cfg.data, split=split, seed=seed, cache_dir=cfg.data.cache_dir)
    return DataLoader(
        ds,
        batch_size=batch_size,
        shuffle=(split == "train"),
        num_workers=num_workers,
        collate_fn=collate_synthetic,
    )


def run_single_seed(cfg, seed: int, device: torch.device, run_dir: Path, quick: bool = False) -> dict:
    """Train + evaluate one seed."""
    train_loader = _make_loaders(cfg, "train", cfg.train.batch_size, cfg.train.num_workers, seed)
    val_loader = _make_loaders(cfg, "val", cfg.train.batch_size, cfg.train.num_workers, seed)
    test_loader = _make_loaders(cfg, "test", cfg.train.batch_size, cfg.train.num_workers, seed)
    ood_loader = _make_loaders(cfg, "ood", cfg.train.batch_size, cfg.train.num_workers, seed)

    # Filter out fields that aren't model kwargs
    model_kwargs = {}
    for key in ("kappa", "sigma", "gamma", "eps", "rho_mode", "K", "width", "depth", "readout", "rho_shared"):
        if hasattr(cfg.model, key):
            model_kwargs[key] = getattr(cfg.model, key)

    model = build_model(cfg.model.name, **model_kwargs)

    # Parameter matching for M4
    if cfg.model.name == "M4":
        m0 = build_model("M0", **model_kwargs)
        best_w = M4.adjust_width_to_match(m0)
        model = build_model("M4", width=best_w, depth=model_kwargs.get("depth", 3))

    t0 = time.time()
    fit_result = fit(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        cfg=cfg.train,
        run_dir=run_dir,
        device=device,
        seed=seed,
        config=cfg,
        progress=not quick,
    )
    train_time = time.time() - t0

    # Evaluate on test
    from pdo_lesion.eval import dice_at_threshold, image_level_auroc, pixel_auroc_auprc

    model.eval()
    all_logits = []
    all_masks = []
    all_labels = []
    all_radii = []
    with torch.no_grad():
        for batch in test_loader:
            x = batch["image"].to(device)
            mask = batch["mask"].to(device)
            logits, _ = model(x, return_intermediates=True)
            all_logits.append(logits.detach().cpu())
            all_masks.append(mask.detach().cpu())
            all_labels.append(batch["label"].cpu())
            all_radii.append(batch["radius"].cpu())

    logits_cat = torch.cat(all_logits, dim=0)
    masks_cat = torch.cat(all_masks, dim=0)
    labels_cat = torch.cat(all_labels, dim=0)
    radii_cat = torch.cat(all_radii, dim=0)

    auroc, auprc = pixel_auroc_auprc(logits_cat, masks_cat)
    dice = dice_at_threshold(logits_cat, masks_cat, 0.5)
    img_auroc = image_level_auroc(logits_cat.max(dim=-1)[0].max(dim=-1)[0], labels_cat)

    test_metrics = {
        "test_auroc": auroc,
        "test_auprc": auprc,
        "test_dice@0.5": dice,
        "test_image_auroc": img_auroc,
    }

    # OOD evaluation
    ood_logits = []
    ood_masks = []
    ood_labels = []
    with torch.no_grad():
        for batch in ood_loader:
            x = batch["image"].to(device)
            mask = batch["mask"].to(device)
            logits, _ = model(x, return_intermediates=True)
            ood_logits.append(logits.detach().cpu())
            ood_masks.append(mask.detach().cpu())
            ood_labels.append(batch["label"].cpu())

    ood_logits_cat = torch.cat(ood_logits, dim=0)
    ood_masks_cat = torch.cat(ood_masks, dim=0)
    ood_labels_cat = torch.cat(ood_labels, dim=0)
    ood_auroc, ood_auprc = pixel_auroc_auprc(ood_logits_cat, ood_masks_cat)

    test_metrics["ood_auroc"] = ood_auroc
    test_metrics["ood_auprc"] = ood_auprc

    # Save metrics
    metrics_path = run_dir / f"metrics_seed{seed}.json"
    full_metrics = {
        **fit_result,
        **test_metrics,
        "train_time_s": train_time,
        "seed": seed,
    }
    write_json(metrics_path, full_metrics)

    return full_metrics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PDO-lesion pilot CLI")
    parser.add_argument("--config", required=True, help="Path to YAML config file")
    parser.add_argument("--seeds", type=int, nargs="+", default=[0], help="Random seeds to run")
    parser.add_argument("--quick", action="store_true", help="Quick smoke mode (tiny data, 2 epochs)")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    if args.quick:
        cfg = load_config("configs/quick.yaml")

    device = resolve_device(cfg.device)
    seed_everything(args.seeds[0])

    run_dir = Path(cfg.output_dir) / f"{cfg.run_name}_quick" if args.quick else Path(cfg.output_dir) / cfg.run_name
    run_dir.mkdir(parents=True, exist_ok=True)

    # Save resolved config + provenance
    save_resolved_config(cfg, run_dir / "config.yaml")
    write_provenance(run_dir, config=cfg, extra={"quick": args.quick, "device": str(device)})

    all_results = []
    for seed in args.seeds:
        seed_run_dir = run_dir / f"seed{seed}"
        res = run_single_seed(cfg, seed, device, seed_run_dir, quick=args.quick)
        all_results.append(res)

    # Aggregate across seeds
    agg = {
        "n_seeds": len(args.seeds),
        "test_auroc_mean": float(sum(r["test_auroc"] for r in all_results) / len(all_results)),
        "test_auprc_mean": float(sum(r["test_auprc"] for r in all_results) / len(all_results)),
        "test_dice_mean": float(sum(r["test_dice@0.5"] for r in all_results) / len(all_results)),
        "test_image_auroc_mean": float(sum(r["test_image_auroc"] for r in all_results) / len(all_results)),
        "ood_auroc_mean": float(sum(r["ood_auroc"] for r in all_results) / len(all_results)),
        "ood_auprc_mean": float(sum(r["ood_auprc"] for r in all_results) / len(all_results)),
        "train_time_mean_s": float(sum(r["train_time_s"] for r in all_results) / len(all_results)),
    }
    write_json(run_dir / "aggregate_metrics.json", agg)

    # Markdown summary table
    table = markdown_table(
        ["metric", "mean"],
        [[k, f"{v:.6f}"] for k, v in agg.items()],
    )
    (run_dir / "summary.md").write_text(table)

    print("Aggregate results:")
    for k, v in agg.items():
        print(f"  {k}: {v:.6f}")
    print(f"\nResults saved to {run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
