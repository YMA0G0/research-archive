# Five-Seed B1/B2/B4 Architecture + Evaluation Audit — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: exploratory restricted-data audit; 5 paired seeds for B1/B2/B4; mixed + hypothesis-generating; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Does audit-grade reconciliation across five paired seeds for B1/B2/B4 show consistent WSG B4 advantage, what baselines remain absent, what is mixed vs consistent, and what would justify stronger clinical/confirmatory claims? On-disk reports are exploratory + restricted; results are withheld. Conservative status remains `INCONCLUSIVE`, not confirmatory.

## Method (what was actually implemented, with code paths)
- Five-seed source runs already recorded: `EXP-DICE-8EP`, `EXP-DICE-8EP-S345`, `EXP-DICE-8EP-S345_*`, `EXP-DICE-8EP_*`, `reports/7/EXP-DICE-8EP.json`, `reports/8/EXP-DICE-8EP-S345*`, `reports/8/FULLVAL_DICE_S345.json`, `reports/8/DIAGNOSTICS_DICE_S345.json`, `reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`.
- Reconciliation + analysis `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `CONTROLLED_PROTOCOL.md`, `ANALYSIS_CONTROLLED_DICE_5SEED.json`, `ANALYSIS_CONTROLLED_DICE.json`, `reports/9/wsg_report_20261127/README.md`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `AUDIT_METRICS.json`.
- Architecture verification `synthetic_exp_clean/wsg/src/wsg/baselines.py`, `layer_torch.py`, `gain.py`, `metrics.py`, `metrics_agg.py`, `bootstrap.py`, `train.py`, `evaluate.py`; analysis `synthetic_exp_clean/wsg/scripts/analyze_controlled_dice.py`, `analyze_full_population.py`, `diagnose_dice_checkpoints.py`, `evaluate_full_val_checkpoints.py`.
- Conditions verified in audit: full restricted TRAIN63/VAL21; same protocol fields across runs; shared checksums referenced; B1/B2/B4 params verified; B1 `WSGFixed`, B2 `WSGGlobalGain`, B4 `WSGModel`; B4 spatial gains vs B2 global vs B1 fixed; B4 WSG-F shared wavelet structure; no test; no restricted outputs reproduced.
- Evaluation verified: lesion metric `lesion_detection_metrics`; 2D-4conn; diameter formula + bins `[0,2,4,8,12,16,inf)`; diameter recomputation + conservation checks; per-patient + pooled + patient-macro; paired patient-cluster bootstrap; influential-patient LOPO; lesion-size; probability/prevalence diagnostics; no XS/S/M/L; no 3D; no FROC.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json` | 5-seed pooled/patient-macro; paired bootstrap; cross-seed; LOPO; restricted numeric values not reproduced | Executed analysis |
| `reports/8/ANALYSIS_CONTROLLED_DICE.json`, `DIAGNOSTICS_DICE_S345.json`, `FULLVAL_DICE_S345.json`, `EXP-DICE-8EP-S345*` | Source + diagnostics + full-VAL + additional recorded seeds; results withheld | Executed restricted runs + analysis |
| `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `CONTROLLED_PROTOCOL.md` | 2-seed + 5-seed context + protocol + limits; no confirmatory | Executed + recorded analysis |
| `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `AUDIT_METRICS.json`, `make_audit_figures.py` | Architecture audit; protocol consistency; params; diameter recomputation; reconciliation 2→5; influential patient; standard CNN absence; measured vs hypothesized | Implemented + executed audit |
| `reports/9/wsg_report_20261127/README.md`, `main.pdf`, `make_figures.py`, `figures/`, `main.tex` | Report packaging + provenance + restricted-derived figure list; no restricted-derived figure reproduced | Implemented report; executed compilation in repo |
| `reports/11/B6_BENCHMARK_REPORT.md` | Separate B6 contrast; B6 not part of B1/B2/B4 five-seed; results withheld | Separate line context |
| `reports/7/`, `outputs/`, `checkpoints/`, `predictions/` | Source restricted runs/outputs; not reproduced | Executed restricted runs; outputs not copied |
| `src/wsg/`, `scripts/`, `tests/` | Code + verification infrastructure | Implemented + tested synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. Five paired seeds completed for B1/B2/B4 under the recorded exploratory protocol; results are withheld; no restricted numeric metric, per-patient result, lesion bin, run output, checkpoint, image, mask, or patient id is reproduced. (source: `reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `reports/9/wsg_report_20261127/README.md`)
2. Reconciliation across 2→5 seeds is explicitly treated as seed-sensitivity + reproducibility checking, not silent contradiction; conclusions are calibrated; results withheld. (source: `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md` §5, `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/9/wsg_report_20261127/README.md`)
3. Consistent + mixed findings are separated. Source audit says some pooled/patient-macro Dice findings are consistently supported over B1 in recorded 5-seed B4 analysis, but B4 vs B2 is mixed; lesion-size results mixed; recall findings mixed + sensitive; no uniform advantage across all metrics/patients/bins. Results withheld. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`)
4. Influential-patient sensitivity persists; pooled recall can be sensitive to one high-lesion-burden patient; LOPO + per-patient variability + influential analysis recorded; aggregate metrics can hide per-patient total failure. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md` §6, `reports/7/FINAL_REPORT.md`)
5. Architecture facts verified: B1 `WSGFixed`, B2 `WSGGlobalGain`, B4 `WSGModel`, B6 `ReferenceUNet`, B3 `CNNFrontEndModel`; parameter counts recorded; B1 is not conventional raw CNN; B1 is wavelet + U-Net; B4 adds spatial per-scale bounded gains; no genuine standard CNN baseline under controlled protocol in B1/B2/B4. (source: `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md` §1, §2, §8; `src/wsg/baselines.py`)
6. Missing baselines remain absent: B3/B5/B6/B7 under Dice not in this B1/B2/B4 five-seed line; B6 is separate; no capacity-matched ablation isolating 700-vs-8/0 gain params; no Dice+focal; no 3D/FROC; no standard CNN fairness proof inside this line. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/10`, `reports/BLOCKERS.md`, `reports/11/B6_BENCHMARK_REPORT.md`, `reports/12/EXP-RF-LRF-20EP_REPORT.md`)
7. Confirmatory gates remain unmet: numeric not frozen; matching IoU + prob threshold not frozen in exploratory runs; no TEST; no human §2B + Phase-5 freeze; no independent confirmatory review; no clinical claim. (source: `reports/5/PROTOCOL_FREEZE.md`, `reports/BLOCKERS.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/8/CONTROLLED_PROTOCOL.md`)

## Conclusion (one paragraph justifying the status)
The five-seed audit is **INCONCLUSIVE** for stronger claims because it strengthens calibrated hypothesis-generating findings for B1/B2/B4 under restricted exploratory conditions while documenting mixed effects, influential-patient sensitivity, reproducibility limits, protocol fields left UNFROZEN, absent baselines, sealed TEST, and unmet confirmatory requirements. Five paired seeds are an improvement over 2 but not a pre-registered confirmatory test; no restricted results are reproduced; results are **withheld**. Conservative reading chooses weaker `INCONCLUSIVE` over `DISCOVERY` or `NEGATIVE`. No clinical/medical claim; no re-run; no new numbers.

## Limits (what this does NOT show)
- Results withheld; no restricted metric, patient-level result, lesion-bin count, output, checkpoint, image, mask, id, or dataset-derived figure.
- No confirmatory significance claim; no frozen numeric + matching + threshold + alpha/margin + test protocol; no independent confirmatory review.
- No TEST evaluation; no clinical utility; no medical diagnosis; no external generalization; no multi-cohort replication.
- No B3/B5/B6/B7 Dice comparison in this line; no B6 proof inside B1/B2/B4; no parameter-matched ablation; no B5 long-run confirmatory; no LRF proof.
- No 3D lesion / FROC / AP / FP-scan / XS/S/M/L; 2D slice 4-connected evaluation only.
- No causal proof that WSG gains cause improvement; mechanistic + paired findings are descriptive exploratory.

## Sources
- `synthetic_exp_clean/wsg/reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`
- `synthetic_exp_clean/wsg/reports/8/ANALYSIS_CONTROLLED_DICE.json`
- `synthetic_exp_clean/wsg/reports/8/DIAGNOSTICS_DICE_S345.json`
- `synthetic_exp_clean/wsg/reports/8/FULLVAL_DICE_S345.json`
- `synthetic_exp_clean/wsg/reports/8/EXP-DICE-8EP-S345.json`
- `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_METRICS.json`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/make_audit_figures.py`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/README.md`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/main.pdf`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/main.tex`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP.json`
- `synthetic_exp_clean/wsg/reports/7/FULLVAL_DICE_8EP.json`
- `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_REPORT.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/gain.py`
- `synthetic_exp_clean/wsg/scripts/analyze_controlled_dice.py`
- `synthetic_exp_clean/wsg/scripts/evaluate_full_val_checkpoints.py`
- Run ids: `EXP-DICE-8EP`, `EXP-DICE-8EP-S345`, `EXP-CNN-UNET-8EP`, `EXP-RF-LRF-20EP`, `wsg_report_20261127`
- Commits referenced by repo: `97fc7c2`, `a5a84f4`, `3076abc`, `1e7d74e`, `da1417a`, `5f8fd6b`
