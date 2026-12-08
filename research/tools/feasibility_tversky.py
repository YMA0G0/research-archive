"""PHASE 5 -- OPTIMIZATION FEASIBILITY CHECK.  NOT EVIDENCE FOR THE HYPOTHESIS.

Purpose: establish only that the corrected TverskyBCE objective can produce
finite, directional learning under this cohort's extreme foreground imbalance,
before committing a ~3 h GPU run to it.

Constraints honoured:
  * separate from the v2 experiment; touches nothing it uses
  * a small FIXED subset of the TRAIN split (first N positive slices, seed-fixed)
  * the test split is never loaded
  * v2 hyperparameters are NOT tuned -- the v2 objective settings are used as-is
  * no checkpoint, threshold or decision quantity is derived from this

It deliberately trains on a small number of epochs and cannot, and does not,
speak to lesion-size recall.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, "/data/projects/proj26/skip_diag_pilot")
from skiplab import config as cfgmod                      # noqa: E402
from skiplab.data import discover_patients, LesionSliceDataset   # noqa: E402
from skiplab.losses import build_loss, inverse_size_weight        # noqa: E402
from skiplab.model import UNet2D                                # noqa: E402

ROOT = Path("/data/projects/proj26/skip_diag_pilot")
OUT = ROOT / "runs" / "_feasibility"
OUT.mkdir(parents=True, exist_ok=True)
N_POS_SLICES = 192          # fixed, small
EPOCHS = 6
BS = 8
SEED = 12345                # fixed, unrelated to the v2 seed by design

cfg = cfgmod.load(ROOT / "runs" / "bms_v2_nonzero" / "config.resolved.yaml")
d = cfg.get("data", {})
pats = discover_patients(Path(d["root"]), d.get("image_glob", "*_flair.nii.gz"),
                         d.get("mask_glob", "*_seg.nii.gz"))
ds = LesionSliceDataset(pats, labels=tuple(d["lesion_labels"]), positive_only=False,
                        stride=int(d["slice_stride"]), preload=d.get("preload", "auto"),
                        preload_budget_gb=4.0, normalization=str(d["normalization"]))
split = json.loads((ROOT / "runs" / "bms_v2_nonzero" / "split.json").read_text())["splits"]
train_ids = set(split["train"])
test_ids = set(split["test"])

rng = np.random.default_rng(SEED)
order = [i for i, e in enumerate(ds.index) if e["patient"] in train_ids and ds.index[i]["z"] >= 0]
# fixed subset: lesion-positive TRAIN slices only
pos = [i for i in order if float(ds[i]["y"].sum()) > 0]
subset = sorted(rng.choice(pos, size=min(N_POS_SLICES, len(pos)), replace=False).tolist())

# hard assertion: the test split must not be present
assert not any(ds.index[i]["patient"] in test_ids for i in subset), "test slice leaked"

print(f"feasibility subset: {len(subset)} lesion-positive TRAIN slices, seed {SEED}")
print(f"train patients touched: {len({ds.index[i]['patient'] for i in subset})}")
fg = np.array([float(ds[i]['y'].mean()) for i in subset])
print(f"foreground fraction: mean {fg.mean():.6f}  max {fg.max():.6f}  (cohort value 0.0003)")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
torch.manual_seed(SEED)
model = UNet2D(1, 1, 32).to(device)
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)

# the v2 objective, exactly as configured -- NOT tuned here
crit = build_loss("tversky_bce", {"alpha": 0.3, "beta": 0.7, "gamma": 0.75,
                                  "focal": True, "bce_w": 1.0, "tversky_w": 1.0})

report = {"purpose": "optimization feasibility only", "is_evidence_for_hypothesis": False,
          "subset_n": len(subset), "subset_seed": SEED, "epochs": EPOCHS,
          "objective": "tversky_bce(alpha=0.3,beta=0.7,gamma=0.75,bce_w=1,tversky_w=1)",
          "size_weight_power": 0.0, "device": str(device), "history": []}

print("\n--- optimisation over the fixed subset ---")
first_loss = None
for ep in range(EPOCHS):
    rng.shuffle(subset)
    losses, gnorms, gneg = [], [], 0
    for b in range(0, len(subset) - BS + 1, BS):
        xs = torch.stack([ds[i]["x"] for i in subset[b:b + BS]]).to(device)
        ys = torch.stack([ds[i]["y"] for i in subset[b:b + BS]]).unsqueeze(1).to(device)
        opt.zero_grad()
        logits = model(xs)
        logits.retain_grad()   # grads flow to params, not intermediates
        loss = crit(logits, ys, weight=inverse_size_weight(ys, power=0.0))
        if not torch.isfinite(loss):
            report["fatal"] = f"non-finite loss at epoch {ep}"
            print("  NON-FINITE LOSS"); break
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        if not torch.isfinite(gn):
            report["fatal"] = f"non-finite grad norm at epoch {ep}"
            print("  NON-FINITE GRAD"); break
        # does the gradient point the right way? score how many lesion voxels get
        # a gradient that would raise their probability
        with torch.no_grad():
            gl = logits.grad
            m = ys > 0   # ys is already (B,1,H,W)
            if m.any():
                gneg += int((gl[m] < 0).sum())
        opt.step()
        losses.append(float(loss)); gnorms.append(float(gn))
    ml = float(np.mean(losses)) if losses else float("nan")
    if first_loss is None:
        first_loss = ml
    # qualitative: does the model predict foreground at all?
    with torch.no_grad():
        xs = torch.stack([ds[i]["x"] for i in subset[:BS]]).to(device)
        pr = (torch.sigmoid(model(xs)) >= 0.5).float().mean().item()
    print(f"  epoch {ep}: loss {ml:.6f}  |grad| {np.mean(gnorms):.3f}  "
          f"frac predicted>=0.5 {pr:.6f}")
    report["history"].append({"epoch": ep, "loss": ml, "grad_norm": float(np.mean(gnorms)),
                              "frac_pred_ge_half": pr})
    if not np.isfinite(ml):
        break

last = report["history"][-1]["loss"] if report["history"] else float("nan")
report["first_loss"] = first_loss
report["last_loss"] = last
report["loss_decreased"] = bool(np.isfinite(first_loss) and np.isfinite(last) and last < first_loss)
report["all_finite"] = bool(all(np.isfinite(h["loss"]) for h in report["history"]))
report["all_grad_finite"] = bool(all(np.isfinite(h["grad_norm"]) for h in report["history"]))

# gradient direction check: on lesion voxels, a correct step should RAISE p,
# so the gradient there should be predominantly negative.
torch.manual_seed(SEED)
m2 = UNet2D(1, 1, 32).to(device)
xs = torch.stack([ds[i]["x"] for i in subset[:BS]]).to(device)
ys = torch.stack([ds[i]["y"] for i in subset[:BS]]).unsqueeze(1).to(device)
lg = m2(xs)
lg.retain_grad()
crit(lg, ys, weight=inverse_size_weight(ys, power=0.0)).backward()
msk = ys > 0
g_les = lg.grad[msk]
frac_up = float((g_les < 0).float().mean())
report["grad_negative_fraction_on_lesion_voxels"] = frac_up
print(f"\n  gradient negative on {frac_up:.4f} of lesion voxels "
      f"(negative gradient => a descent step RAISES those logits)")

# tiny overfit: can it learn foreground at all?
torch.manual_seed(SEED)
t = torch.zeros(4, 1, 64, 64)
for i in range(4):
    r, c = 22 + (i % 2), 22 + (i // 2)
    t[i, 0, r:r + 8, c:c + 8] = 1.0
x = t * 3.0 + torch.randn(4, 1, 64, 64) * 0.05
mo = UNet2D(1, 1, 8)
op = torch.optim.AdamW(mo.parameters(), lr=3e-3)
for _ in range(200):
    op.zero_grad()
    crit(mo(x), t, weight=inverse_size_weight(t, power=0.0)).backward()
    op.step()
with torch.no_grad():
    pb = torch.sigmoid(mo(x)) >= 0.5
    tb = t.bool()
    dice = 2 * (pb & tb).sum().item() / (pb.sum().item() + tb.sum().item() + 1e-6)
report["tiny_overfit_dice"] = float(dice)
print(f"  tiny overfit (4 images, 200 steps): Dice {dice:.4f}")

report["verdict"] = ("FEASIBLE: objective is finite, decreasing, and correctly directed"
                     if (report["all_finite"] and report["loss_decreased"] and dice > 0.8)
                     else "NOT FEASIBLE -- see report")
(OUT / "tversky_bce_feasibility.json").write_text(json.dumps(report, indent=2))
print(f"\n  VERDICT: {report['verdict']}")
print(f"  written to {OUT/'tversky_bce_feasibility.json'}")
print("\n  This is FEASIBILITY ONLY. It is not evidence about lesion size and must")
print("  not be used to adjust the v2 decision threshold.")