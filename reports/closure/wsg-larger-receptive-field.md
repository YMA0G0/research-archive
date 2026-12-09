# Larger Receptive Field Ablations B4-LRF / B6-LRF, 20 Epochs, 5 Seeds — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: exploratory restricted-data controlled arm; no reproducible improvement; collapse + param confounds; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Does increasing receptive field improve performance under otherwise controlled conditions for B4-WSG and raw U-Net baselines? `B4-LRF` uses increased `ρ_0` for B4 without added params; `B6-LRF` uses a deeper raw U-Net for B6 with added params. No restricted results are reproduced; method + status + results withheld. Conservative closure is `INCONCLUSIVE`, not confirmatory `NEGATIVE`, because results are mixed + collapse-confounded + not capacity-matched.

## Method (what was actually implemented, with code paths)
- Implementation `synthetic_exp_clean/wsg/src/wsg/baselines.py`: `WSGModel`, `WSGModelLRF`, `ReferenceUNet`, `ReferenceUNetLRF`, `build_baseline`, `kwargs_for`, `parameter_count`; Construction C `layer_torch.py`; wavelet bank `bank.py`; metrics `metrics.py`, `metrics_agg.py`.
- Run id `EXP-RF-LRF-20EP`; artifacts `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP.json`, `EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP_partial.json`; checkpoint output dir referenced not copied.
- Controlled arm recorded: restricted BrainMetShare TRAIN/VAL; full eligible population; same protocol as recorded; 4 model arms; 5 paired seeds; 20 epochs; soft Dice +1 smoothing; no test; no restricted outputs reproduced. Model arms:
  - `B4` baseline WSG `ρ_0` recorded baseline; no param increase.
  - `B4-LRF` larger `ρ_0` recorded value `1.4`; no param increase; same B4 `J`, `base_width`, `depth`, gain machinery, loss/optimizer/schedule/augmentation/epochs; larger receptive field via `ρ_0`.
  - `B6` raw U-Net baseline.
  - `B6-LRF` raw U-Net `depth=3`; adds params; not capacity-matched; name suggests larger RF but confounded.
- Runner `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`; analysis `analyze_full_population.py`, `analyze_controlled_dice.py`, `evaluate_full_val_checkpoints.py`.
- Paired comparisons recorded with patient-cluster bootstrap + per-seed `ΔDice`, `Δrecall`; CIs descriptive, not confirmatory; mixed `n.s.` + collapse notes; no significance testing; no causal claim; no restricted numeric results.
- Conservative source note: numeric runtime/memory/provenance fields are not reproduced; unknown fields marked unverified in repo or withheld here.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/12/EXP-RF-LRF-20EP_REPORT.md` | Source calibrated report: setup + per-seed + aggregate + paired checks + scientific interpretation + limitations; results withheld | Executed + recorded analysis |
| `reports/12/EXP-RF-LRF-20EP.json` | Full record for `EXP-RF-LRF-20EP`; outputs withheld | Executed restricted runs |
| `reports/12/EXP-RF-LRF-20EP_partial.json` | Partial outputs + honest incomplete records; results withheld | Executed partial runs |
| `reports/11`, `reports/8`, `reports/10`, `reports/7`, `reports/12` contrasts | Related B4/B6 + controlled Dice + B6 + audit; not upgrading this line | Separate evidence |
| `src/wsg/baselines.py` | `WSGModel`, `WSGModelLRF`, `ReferenceUNet`, `ReferenceUNetLRF`; param counts; construction | Implemented |
| `src/wsg/layer_torch.py`, `bank.py`, `gain.py`, `unet.py`, `metrics*.py`, `train.py`, `evaluate.py`, `bootstrap.py`, `repro.py` | Shared operator + evaluation + reproducibility + stats | Implemented + tested synthetic checks |
| `scripts/run_full_population_experiment.py`, `analyze_full_population.py`, `evaluate_full_val_checkpoints.py` | Run + paired analysis + full-VAL + checkpoint eval paths | Implemented + executed on recorded runs |
| `reports/BLOCKERS.md`, `reports/EXPERIMENT_LOG.md`, `reports/PROGRESS.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/5/PROTOCOL_FREEZE.md` | Blockers + chronology + required numeric + confirmatory gates | Implemented records |

## Findings (numbered, numbers copied exactly, each with a source)
1. Source run `EXP-RF-LRF-20EP` exists with 4 arms `B4`, `B4-LRF`, `B6`, `B6-LRF`, 5 paired seeds, 20 epochs, no TEST; numeric + per-patient + per-seed + aggregate results are **results withheld**. (source: `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP.json`, run id `EXP-RF-LRF-20EP`)
2. `B4-LRF` increases receptive field by changing `ρ_0`, recorded `B4 ρ0=0.7` baseline vs `B4-LRF ρ0=1.4`, no parameter increase; `B6-LRF` increases `depth`, added params; confound. Numeric params are source-recorded but restricted-data line numeric reproduction is avoided; no restricted results are copied. (source: `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `src/wsg/baselines.py`, `reports/11/B6_BENCHMARK_REPORT.md`)
3. `B4-LRF` vs `B4` recorded verdict: no reproducible LRF improvement for B4; mixed `ΔDice` + `Δrecall` + CIs across seeds; one collapse seed; any improvement in some seeds is not robust across 5 seeds; results withheld. (source: `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP.json`, `BENCHMARK...` contrast `reports/11/BENCHMARK_ANALYSIS.json`)
4. `B6-LRF` vs `B6` recorded verdict: no robust improvement once opposite-arm collapse seed is accounted for; any positive seed is attributed to other arm collapse in source; apparent improvements not robust; one `B4-LRF` collapse; one `B6` collapse in source contrast; `B6-LRF` no collapse in its own arm recorded but cannot infer superiority; results withheld. (source: `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP.json`)
5. `B4-LRF` vs `B6-LRF` recorded verdict: no overall advantage; mixed per-seed `ΔDice` + recall; one `B4-LRF` collapse; not capacity-matched; no claim WSG vs CNN cause; results withheld. (source: `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP.json`, `reports/10`, `reports/11`)
6. Failure details + honesty recorded: total-collapse seeds counted, not hidden; `n_failed=0` means runs completed, not success; checkpoint artifacts not committed; no test; no deletion; no history rewrite; no restricted outputs committed. (source: `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`)
7. Confirmatory status remains blocked: no frozen numeric protocol, no `matching_iou` + prob threshold freeze, no `alpha`, no independent confirmatory review, no test; `B3`, 3D/FROC, `FROC`, FP-scan + XS/S/M/L not shown. (source: `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/5/PROTOCOL_FREEZE.md`, `reports/BLOCKERS.md`, `reports/8/CONTROLLED_PROTOCOL.md`)

## Conclusion (one paragraph justifying the status)
The larger-receptive-field line is **INCONCLUSIVE**. On restricted exploratory evidence, simple receptive-field increases (`B4-LRF`, `B6-LRF`) did not show reproducible improvement over paired baselines under the recorded 20-epoch 5-seed conditions; mixed CIs, collapse, param/capacity confounds, influential seeds, and sensitivity to which arm collapsed weaken any stronger claim. `NEGATIVE` would overstate causal rejection; `DISCOVERY` would overstate supported improvement; `NO-GO` would overstate absolute impossibility. Results are **withheld**; no restricted numeric, checkpoint, run output, image, mask, patient id, or patient-level detail is reproduced. No clinical/confirmatory claim.

## Limits (what this does NOT show)
- Results withheld; no restricted metric, per-seed + per-patient + aggregate numeric, CI numeric, checkpoint, run output, image, mask, patient id, or dataset-derived figure.
- Does not prove receptive field can never help; only this controlled 20-epoch 5-seed arm recorded no reproducible improvement.
- Does not isolate RF causality when `B6-LRF` adds params + `B4-LRF` changes `ρ_0` only; no capacity-matched ablation.
- No confirmatory significance; CIs are descriptive patient-cluster; no alpha; no frozen matching + threshold + numeric; no test; no clinical.
- No 3D/FROC; no full-VAL confirmatory; no independent confirmatory review.
- Conservative unverified items are marked; no new numbers; no re-run.

## Sources
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_REPORT.md`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP.json`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_partial.json`
- `synthetic_exp_clean/wsg/reports/12/CONTROLLED_PROTOCOL.md` if present
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md`
- `synthetic_exp_clean/wsg/reports/11/BENCHMARK_ANALYSIS.json`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/bank.py`
- `synthetic_exp_clean/wsg/src/wsg/unet.py`
- `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`
- `synthetic_exp_clean/wsg/scripts/analyze_full_population.py`
- Run id `EXP-RF-LRF-20EP`
- Checkpoint output `synthetic_exp_clean/wsg/outputs/ckpt_rflrf20ep/` (referenced; not copied)
