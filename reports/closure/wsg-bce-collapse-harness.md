# WSG BCE Collapse Harness — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: restricted-data exploratory evidence; collapse observed; causal factor not isolated; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Does the existing BCE-only training harness fail on full restricted BrainMetShare TRAIN/VAL because of class imbalance, or because of loss choice, epoch budget, population coverage, optimization, evaluation threshold, or their interaction? Existing restricted runs record collapse under BCE-only conditions and separate exploratory evidence when loss is changed; cause not isolated. Results are withheld; method + status only.

## Method (what was actually implemented, with code paths)
- Training harness `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py` → `synthetic_exp_clean/wsg/src/wsg/train.py`; evaluation `synthetic_exp_clean/wsg/src/wsg/evaluate.py`; metrics `synthetic_exp_clean/wsg/src/wsg/metrics.py`, `metrics_agg.py`.
- `_loss_fn(loss="bce"|"dice")`: BCE uses `binary_cross_entropy_with_logits`; `loss="dice"` is exploratory soft-Dice +1 smoothing, not frozen; unknown loss rejected. BCE default unchanged.
- Models B1–B7 via `synthetic_exp_clean/wsg/src/wsg/baselines.py`; common protocol fields recorded in `synthetic_exp_clean/wsg/reports/7/`, `reports/8/CONTROLLED_PROTOCOL.md`, `reports/11/B6_BENCHMARK_REPORT.md`. No clinical claims; no restricted outputs reproduced.
- Real restricted TRAIN/VAL runs inspected on disk (not re-run): `EXP-FULL-1EP`, `EXP-FULL-B6B7`, `EXP-DUR-12EP`, `EXP-DUR-3EP_partial`, `EXP-DICE-8EP`, `EXP-CNN-UNET-8EP`, `EXP-RF-LRF-20EP`, `EXP-CNN-UNET-8EP`, `B5_WSG_COHERENCE_vs_B4`, `B4_*` runs; artifacts under `synthetic_exp_clean/wsg/reports/`, `outputs/`, `experiments/`.
- Post-hoc verification `BCE_COLLAPSE_VERIFICATION.json`; audit `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`; governance `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/5/PROTOCOL_FREEZE.md`.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md` | Final synthesis: BCE collapse; what changed in Dice arm; cause not isolated; restricted results withheld | Executed checks; recorded analysis |
| `synthetic_exp_clean/wsg/reports/7/BCE_COLLAPSE_VERIFICATION.json` | Post-hoc saved-checkpoint verification of no predicted outputs, sampled VAL outputs, val-loss, gain checks; restricted numeric results not reproduced | Executed verification on saved checkpoints |
| `synthetic_exp_clean/wsg/reports/7/EXP-FULL-1EP_MERGED.json` | BCE 1ep full-population B1–B7 recorded; results withheld | Executed restricted runs |
| `synthetic_exp_clean/wsg/reports/7/EXP-FULL-B6B7.json` | BCE 1ep B6/B7 records; results withheld | Executed restricted runs |
| `synthetic_exp_clean/wsg/reports/7/EXP-DUR-12EP.json` | BCE 12ep B4/B2 records; results withheld | Executed restricted runs |
| `synthetic_exp_clean/wsg/reports/7/EXP-DUR-3EP_partial.json` | Partial BCE run; results withheld | Executed partial run |
| `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP.json` | Alternative loss arm; results withheld | Executed restricted runs |
| `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md` | Separate B6 soft-Dice benchmark; results withheld | Executed restricted runs |
| `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md` | Confirms BCE-1ep B6/B3 collapse in original arm; no genuine standard CNN under Dice; no overclaim | Implemented audit |
| `synthetic_exp_clean/wsg/reports/BLOCKERS.md`, `EXPERIMENT_LOG.md`, `PROGRESS.md` | Blockers + chronology + calibration; alternatives untested; compute limits | Implemented records |
| `synthetic_exp_clean/wsg/src/wsg/train.py`, `evaluate.py`, `baselines.py`, `metrics.py` | Code paths for loss, evaluation, models, metric matching | Implemented |

## Findings (numbered, numbers copied exactly, each with a source)
1. BCE-only harness failure is recorded across full eligible restricted populations in existing artifacts; results are withheld. (source: `synthetic_exp_clean/wsg/reports/7/EXP-FULL-1EP_MERGED.json`, `EXP-FULL-B6B7.json`, `EXP-DUR-12EP.json`, `FINAL_REPORT.md`)
2. Existing diagnostics check saved checkpoints + sampled VAL outputs + val-loss + gain statistics + decision-threshold outputs; restricted numeric results are withheld. (source: `synthetic_exp_clean/wsg/reports/7/BCE_COLLAPSE_VERIFICATION.json`, `FINAL_REPORT.md`)
3. The causal factor is not isolated; repo says loss, epochs, population coverage, baseline coverage, optimization, and alternatives were not tested independently; conservative status is `INCONCLUSIVE`, not a causal `NEGATIVE`. (source: `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`, `reports/BLOCKERS.md`, `reports/EXPERIMENT_LOG.md`)
4. BCE-only vs soft-Dice comparisons are not a pure single-factor isolation because multiple conditions changed; `val_loss` in Dice runs remains BCE for record but selection uses final-epoch checkpoint. (source: `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`, `reports/8/CONTROLLED_PROTOCOL.md`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`)
5. Alternative losses and rebalancing remain untested/open in this line: weighted BCE, focal, Dice+focal with preregistered weights, resampling, augmentation, class rebalancing, longer budgets in some arms; no invented loss weights. (source: `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/BLOCKERS.md`, `reports/5/PROTOCOL_FREEZE.md`)
6. Any improvement seen in other lines is not evidence that BCE-only collapse was repaired unless same BCE harness is tested; separate exploratory soft-Dice arms do not prove loss-vs-population-vs-epoch causality. (source: `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`, `reports/PROGRESS.md`)

## Conclusion (one paragraph justifying the status)
The harness line is **INCONCLUSIVE** rather than `NEGATIVE` because restricted evidence supports that BCE-only runs collapse and alternative-loss runs learn, but the repo explicitly says the cause is not isolated and relevant alternatives were not tested. What can be said conservatively is that the BCE-only harness, as run, did not produce usable segmentation on recorded restricted runs; it cannot support a causal claim that class imbalance alone, loss alone, epochs alone, or population coverage alone explains failure. Results are **withheld**; no restricted metric, checkpoint, run output, patient identifier, or patient-level detail is reproduced. No clinical or confirmatory claim.

## Limits (what this does NOT show)
- No restricted dataset-derived metrics, outputs, checkpoints, images, masks, patient ids, or patient-level details.
- No proof of class-imbalance causality; no controlled one-factor ablation across loss × epochs × population × optimization × threshold.
- No confirmatory statistical test, frozen numeric thresholds, clinical evaluation, 3D/FROC analysis, or TEST access.
- No proof weighted BCE/focal/Dice+focal would or would not prevent collapse.
- No re-run; no new numbers; no test-set inspection; no real data committed.
- Conservative choice: `INCONCLUSIVE`, not `NEGATIVE`, because collapse observation does not equal isolated hypothesis refutation.

## Sources
- `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`
- `synthetic_exp_clean/wsg/reports/7/BCE_COLLAPSE_VERIFICATION.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-FULL-1EP_MERGED.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-FULL-B6B7.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DUR-12EP.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DUR-3EP_partial.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP.json`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/src/wsg/train.py`
- `synthetic_exp_clean/wsg/src/wsg/evaluate.py`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`
- Run ids: `EXP-FULL-1EP`, `EXP-FULL-B6B7`, `EXP-DUR-12EP`, `EXP-DUR-3EP`, `EXP-DICE-8EP`, `EXP-CNN-UNET-8EP`
- Commit `97fc7c2`
