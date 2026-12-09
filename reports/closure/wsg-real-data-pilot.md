# WSG Real-Data Phase 6 Pilot B1–B7 — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: exploratory restricted-data pilot + corrections + later full-population context; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
What did the original WSG real-data Phase-6 pilot establish before full-population correction, what was corrected, and which conclusions persist in corrected later restricted evidence? The original tiny honest subset + two-seed + one-epoch + B1–B7 evaluation did not show B4/WSG superiority; insufficient evidence prevents a confirmatory negative. Results are withheld; no restricted numbers, patient ids, outputs, checkpoints, images, masks, or patient-level details are reproduced.

## Method (what was actually implemented, with code paths)
- Original real-data pilot `synthetic_exp_clean/wsg/scripts/run_wsg_real_experiment.py`; output `reports/6/wsg_real_experiment.json`, `wsg_real_experiment_REPORT.md`, `wsg_real_experiment_partial.json`; `phase6_real_b1b7`, `phase6_real_b1b7_multiseed`, `phase6_real_smoke`, `phase6_real_b1b7_smoke`, `phase6_real_smoke.json`, `phase6_real_b1b7_smoke.json` outputs inspected when present.
- Original protocol source-recorded (not necessarily final protocol): restricted BrainMetShare TRAIN/VAL only; TEST sealed; B1–B7; tiny honest subset; one epoch; two seeds; no test ids/payloads; no PHI; no real data committed; no invented numeric; no remote; no history rewrite. Original run used only-lesion slices + first-N inclusion in historical version before correction; effective vs full population distinction preserved.
- Defect correction `synthetic_exp_clean/wsg/reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `patient_inclusion_report.json`, `wsg/scripts/audit_patient_inclusion.py`, `tests/test_full_population_inclusion.py`; `TRAIN_CAP=None`, `VAL_CAP=None`, `slice_cap=None`, `slice_indices_all`, `patient_inclusion_report`, `no silent patient filtering`; historical artifacts preserved.
- Models `B1 WSGFixed`, `B2 WSGGlobalGain`, `B3 CNNFrontEndModel`, `B4 WSGModel`, `B5 WSGCoherenceModel`, `B6 ReferenceUNet`, `B7 GatedCNN`; `src/wsg/baselines.py`, `layer_torch.py`, `gain.py`, `coherence*.py`, `train.py`, `evaluate.py`, `metrics*.py`, `frozen_eval.py`, `repro.py`, `bootstrap.py`, `unet.py`.
- Later corrected context inspected, scoped separately not folded into original pilot claims:
  - `reports/7/EXP-FULL-1EP_MERGED.json`, `EXP-FULL-B6B7.json`, `EXP-DUR-12EP.json`, `EXP-DICE-8EP.json`, `FULLVAL_DICE_8EP.json`, `ANALYSIS_FULL_POPULATION.json`, `FINAL_REPORT.md`, `EXPERIMENT_LOG.md`.
  - `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `ANALYSIS_CONTROLLED_DICE_5SEED.json`, `CONTROLLED_PROTOCOL.md`.
  - `reports/11/B6_BENCHMARK_REPORT.md`, `EXP-CNN-UNET-8EP`, `BENCHMARK_ANALYSIS.json`.
  - `reports/12/EXP-RF-LRF-20EP`, `EXP-RF-LRF-20EP_REPORT.md`.
  - `reports/9`, `reports/10`, `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/1`, `reports/5`.
- Scripts `run_phase6_real_b1b7.py`, `run_phase6_real_b1b7_multiseed.py`, `run_phase6_real_smoke.py`, `run_full_population_experiment.py`, `analyze_full_population.py`, `analyze_controlled_dice.py`, `evaluate_full_val_checkpoints.py`, `post_training_audit.py`.
- Original pilot findings reportedly `incorrect` by independent reviewers + corrected; effective patients + sample counts + FP-per-slice + lesion-only + provenance + artifact id issues fixed; no restricted numeric result reproduced.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/6/wsg_real_experiment_REPORT.md`, `wsg_real_experiment.json`, `wsg_real_experiment_partial.json` | Original pilot report + outputs + honest negative + limitations + corrections; results withheld | Executed restricted pilot; output inspected |
| `reports/6/phase6_real_b1b7*.json`, `phase6_real_smoke*.json`, `wsg_real_experiment*` | Phase-6 run + smoke + multi-seed + partial artifacts; results withheld | Executed + partial outputs inspected |
| `reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `patient_inclusion_report.json` | Original sample-count defect + correction + inclusion verification; no test | Implemented + executed correction |
| `reports/7/FINAL_REPORT.md`, `EXP-FULL-1EP_MERGED.json`, `EXP-FULL-B6B7.json`, `EXP-DUR-12EP.json`, `EXP-DICE-8EP.json`, `ANALYSIS_FULL_POPULATION.json`, `FULLVAL_DICE_8EP.json` | Later full-population corrected + exploratory evidence; results withheld | Executed + analyzed separate runs |
| `reports/8`, `reports/9`, `reports/10`, `reports/11`, `reports/12` | Five-seed + architecture + CNN + LRF contrasts; no upgrade of original pilot | Executed + audited separate lines |
| `reports/PROGRESS.md`, `EXPERIMENT_LOG.md`, `BLOCKERS.md`, `CORRECTION_REAL_DATA_AUTH.md`, `CORRECTION_DECISIONS_DBB.md`, `reports/1/CORRECTION_CLAIM_LADDER.md` | Honesty + blockers + auth + claim corrections | Implemented records |
| `src/wsg/baselines.py`, `train.py`, `evaluate.py`, `metrics*.py`, `frozen_eval.py`, `repro.py`, `bootstrap.py`, `scripts/` | Code + verification paths | Implemented + tested synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. Original Phase-6 pilot exists + historical corrected source preserved; no restricted numeric, output, checkpoint, image, mask, patient id, patient-level, or patient-cluster result is reproduced; results withheld. (source: `reports/6/wsg_real_experiment_REPORT.md`, `wsg_real_experiment.json`, `wsg_real_experiment_partial.json`, `reports/PROGRESS.md`)
2. Original finding calibrated by repo: on original tiny pilot, WSG B4 did **not** measurably outperform baselines; B4 not shown; not conclusive negative; insufficient seeds + sample + patients + no test + unfrozen numeric. Source report says B4 not `B4>B1/B2/B3`, `B2>B4` in original + `B5>B4` etc. Results withheld. (source: `reports/6/wsg_real_experiment_REPORT.md`, `reports/PROGRESS.md`, `reports/BLOCKERS.md`, `reports/EXPERIMENT_LOG.md`)
3. Correction discovered + fixed sample-count discrepancy; original silent patient-dropping invalidated claims about full-population coverage + split_size `63/21`; original historical artifacts preserved; corrected full-population runs are separate. (source: `reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `reports/7/patient_inclusion_report.json`, `reports/7/FINAL_REPORT.md`, commit `97fc7c2`)
4. Original effective sample honesty preserved; original incorrect split/full-population claims not silently rewritten; source provenance + independent review issues corrected; conservative note: which original patients were excluded + exact counts not reproduced. Results withheld. (source: `reports/6/wsg_real_experiment_REPORT.md`, `reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `reports/7/FINAL_REPORT.md`, `reports/PROGRESS.md`)
5. Later corrected full-population + controlled evidence supersedes original tiny-pilot limits in certain exploratory comparisons; source reports `B4` narrow + mixed findings vs B1/B2 + separate B6 + B5 + LRF lines; no confirmatory. Results withheld. (source: `reports/7/FINAL_REPORT.md`, `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/10`, `reports/11`, `reports/12`, `reports/PROGRESS.md`)
6. Persistent conclusion across lines: no confirmatory + no clinical + no test + no frozen numeric + no external validation; any positive findings remain exploratory + mixed + hypothesis-generating; negative findings in tiny pilot not conclusive. (source: `reports/BLOCKERS.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`, `reports/5/PROTOCOL_FREEZE.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/7/FINAL_REPORT.md`, `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`)

## Conclusion (one paragraph justifying the status)
The real-data pilot line is **INCONCLUSIVE**. Original Phase-6 evidence + corrected sample inclusion + later full-population + 5-seed + CNN + LRF + coherence evidence refines but does not confirm WSG superiority. Original pilot results are **withheld**, original incorrect claims are corrected, original historical artifacts are preserved, and no restricted numeric or patient-level result is reproduced. Conservative choice `INCONCLUSIVE`, not `NEGATIVE`, because original pilot was underpowered + tiny + corrected + exploratory; `DISCOVERY` would overstate support; `NO-GO` would overstate proof of no possible value. No clinical/medical claim; no test; no new run; no new number.

## Limits (what this does NOT show)
- Results withheld; no restricted numeric, checkpoint, output, image, mask, patient id, patient-level, lesion-level, patient-cluster, output-prevalence, size-bin, FP, recall, Dice, precision, F1, runtime numeric, or dataset-derived figure.
- No confirmatory conclusion; no clinical validation; no test-set evaluation; no test inspection; no test-derived quantity.
- Original pilot underpowered + exploratory + corrected; no claim B4 always loses; no claim B4 always wins.
- Later full-population results are separate exploratory lines; no silent rewriting of original historical artifacts.
- No human §2B + numeric + matching + threshold + protocol + test + independent confirmatory review; no TEST.
- No new experiments; no re-run; no invented numeric; conservative `unverified` + results-withheld choices used.

## Sources
- `synthetic_exp_clean/wsg/reports/6/wsg_real_experiment_REPORT.md`
- `synthetic_exp_clean/wsg/reports/6/wsg_real_experiment.json`
- `synthetic_exp_clean/wsg/reports/6/wsg_real_experiment_partial.json`
- `synthetic_exp_clean/wsg/reports/6/phase6_real_b1b7.json`
- `synthetic_exp_clean/wsg/reports/6/phase6_real_b1b7_multiseed.json`
- `synthetic_exp_clean/wsg/reports/6/phase6_real_smoke.json`
- `synthetic_exp_clean/wsg/reports/6/phase6_real_b1b7_smoke.json`
- `synthetic_exp_clean/wsg/reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`
- `synthetic_exp_clean/wsg/reports/7/patient_inclusion_report.json`
- `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`
- `synthetic_exp_clean/wsg/reports/7/EXP-FULL-1EP_MERGED.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-FULL-B6B7.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DUR-12EP.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP.json`
- `synthetic_exp_clean/wsg/reports/7/FULLVAL_DICE_8EP.json`
- `synthetic_exp_clean/wsg/reports/7/ANALYSIS_FULL_POPULATION.json`
- `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`
- `synthetic_exp_clean/wsg/reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/9`, `reports/10`, `reports/11`, `reports/12`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/CORRECTION_REAL_DATA_AUTH.md`
- `synthetic_exp_clean/wsg/reports/CORRECTION_DECISIONS_DBB.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/train.py`
- `synthetic_exp_clean/wsg/src/wsg/evaluate.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics.py`
- `synthetic_exp_clean/wsg/src/wsg/frozen_eval.py`
- `synthetic_exp_clean/wsg/scripts/run_wsg_real_experiment.py`
- `synthetic_exp_clean/wsg/scripts/run_phase6_real_b1b7.py`
- `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`
- `synthetic_exp_clean/wsg/scripts/audit_patient_inclusion.py`
- Commit `97fc7c2`; original historical commit `393f186`
- Run ids `EXP-FULL-1EP`, `EXP-FULL-B6B7`, `EXP-DUR-12EP`, `EXP-DICE-8EP`, `EXP-CNN-UNET-8EP`, `EXP-RF-LRF-20EP`, `B5_WSG_COHERENCE_vs_B4_20261128T040033Z`
