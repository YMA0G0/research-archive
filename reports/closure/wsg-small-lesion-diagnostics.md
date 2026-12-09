# Small-Lesion Diagnostic Analysis — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: restricted-data exploratory forensic diagnostics; verified failure modes + suspected causes; no remedy validated; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
What does on-disk evidence support about small-lesion detection in the WSG B4 family and related baselines, especially tiny components, size cliffs, objective–metric mismatch, probability saturation, heterogeneity, merging artifacts, and receptive-field/coherence/CNN contrasts? What is verified vs suspected, and can any remedy or confirmatory clinical claim be made? Results are withheld; no restricted numeric, patient id, image/mask, checkpoint, run output, patient-level, or dataset-derived figure is reproduced.

## Method (what was actually implemented, with code paths)
- **B4 WSGModel**: `synthetic_exp_clean/wsg/src/wsg/baselines.py`; fixed periodic WSG-F wavelet front-end + spatial bounded gains + U-Net; evaluation `src/wsg/evaluate.py`, `metrics.py`, `metrics_agg.py`, `bootstrap.py`; matching source notes 1-to-1 greedy matching; lesion-only + full-VAL artifacts inspected.
- Diagnostic run `B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN` + `REPORT.md`, `post_training_audit.json`, `size_bins.csv`, `threshold_sweep.csv`, `per_patient.csv`; implemented `wsg/scripts/post_training_audit.py`. No restricted outputs reproduced.
- Forensic runs `B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS`, `B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624`; read-only re-inference + reconciliation + verification + architectural investigation; no re-run.
- Related evidence `B4_WARMSTART_E20_TO_E90_SEED20261127`, `B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01`, `B4_COLDSTART_E0_TO_E90_SEED20261127`, `B5_COLDSTART_E0_TO_E90_SEED20261127`, `B5_WSG_COHERENCE_vs_B4_20261128T040033Z`.
- Cross-line reports `reports/8/DIAGNOSTICS_DICE.json`, `DIAGNOSTICS_DICE_S345.json`, `FULLVAL_DICE_8EP.json`, `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/10`, `reports/11/B6_BENCHMARK_REPORT.md`, `FULLVAL_CNN_UNET.json`, `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `reports/9`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`, `reports/BLOCKERS.md`.
- Conservative source note: original `wsg-small-lesion-diagnostics` output was rewritten to withhold restricted details; no original restricted numeric findings are retained in this output.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`, `post_training_audit.json`, `size_bins.csv`, `threshold_sweep.csv`, `per_patient.csv` | Small-lesion diagnostic + threshold + size + patient + miss + saturation + objective-metric mismatch; results withheld | Executed read-only diagnostic audit |
| `audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS/` | Cold-start forensic reconciliation + size + miss + patient + slice + saturation + silent/merged + transitions; results withheld | Executed read-only forensic analysis |
| `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554/` | Independent verification + discrepancy register + size + IoU + FP filter + high-confidence unmatched + paired + patient/slice + bootstrap; results withheld | Executed read-only verification audit |
| `audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624/RESEARCH_REPORT.md` | PDO small-lesion architecture investigation + mathematical failure modes + proposed `CGF-PDO-Net`; not implemented + tested | Implemented read-only research investigation |
| `reports/8/DIAGNOSTICS_DICE.json`, `DIAGNOSTICS_DICE_S345.json`, `FULLVAL_DICE_8EP.json`, `reports/8/FINAL_REPORT_CONTROLLED_DICE.md` | Probability + lesion-size + patient + full-VAL diagnostics + source-level cautions; results withheld | Executed diagnostics + analysis |
| `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `AUDIT_METRICS.json` | Diameter-bin detection recomputed + independent check + protocol + no overclaim; results withheld | Executed audit + independent recompute |
| `reports/11/B6_BENCHMARK_REPORT.md`, `FULLVAL_CNN_UNET.json`, `BENCHMARK_ANALYSIS.json` | Standard CNN B6 + B4 contrast + lesion-size + FP + patient + collapse + no confirmatory; results withheld | Executed + recorded analysis |
| `reports/12/EXP-RF-LRF-20EP_REPORT.md`, `EXP-RF-LRF-20EP.json` | Larger receptive field ablation + no reproducible + collapse + confounds; results withheld | Executed + recorded analysis |
| `wsg/src/wsg/`, `wsg/scripts/`, `wsg/tests/` | Implementation + metric + diagnostic + verification paths | Implemented + tested synthetic checks |
| `RESEARCH_FOUNDATION_V1.md`, `wsg/SPEC_v1.md`, `reports/1`, `reports/5`, `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`, `reports/1/CORRECTION_CLAIM_LADDER.md` | Small-lesion motivation + non-goals + evidence calibration + blockers + confirmatory gates | Implemented records |

## Findings (numbered, numbers copied exactly, each with a source)
1. Small-lesion detection remains poor in recorded restricted diagnostic runs; no numeric result is reproduced; results withheld. Source audits explicitly discuss small components, size cliff, silent response, size-bin recall, total-failure patients, and missed lesions. (source: `audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`, `audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `reports/11`, `reports/10`)
2. Source-calibrated distinctions preserved: **CONFIRMED** in repo for specific checks vs **SUSPECTED** vs **REFUTED** vs **UNVERIFIED**. Specifically, source notes confirm objective–metric mismatch + small-lesion detection failure + saturation + patient heterogeneity + merging artifacts in recorded audit; suspected spatial localization + generalization + overfitting + mechanism; refuted threshold-only + smooth calibration-drift readings; verified matching `IoU=0.05` rescue checks only if source verification reports them; conservative rewording where source wording says `VERIFIED` vs `CONFIRMED`. Results withheld. (source: `audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554/REPORT.md`, `audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS/REPORT.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`)
3. **Objective–metric mismatch**: training uses pixel-level soft Dice / pooled overlap +1 smoothing in recorded runs, while evaluation uses lesion/component detection + matching + FP + recall + precision + F1 + Dice + full-VAL; improving pixel overlap does not imply small-component detection; source reports train Dice↓ while lesion recall↓ + val BCE↑ scenarios; no claim lesion-level Dice as a defined metric unless source separately says lesion-level F1. (source: `audits/B4_WARMSTART.../REPORT.md`, `reports/8/CONTROLLED_PROTOCOL.md`, `reports/10`, `reports/4/GATE.md`, `src/wsg/train.py`, `metrics.py`)
4. **Size structure + size cliff**: fixed-size bins, fine bins, diameter bins, small components, [0,2) / [2,4) / other lesion-diameter bins are inspected; no XS/S/M/L; no 3D-26; no clinical size claim; which size cliffs are verified numeric values are results withheld. (source: `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `reports/8/DIAGNOSTICS_DICE.json`, `reports/10`, `reports/11`, `reports/12`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `wsg/reports/2/PROTOCOL_DECISIONS.md`)
5. **Silent response + saturation + calibration**: probability outputs in recorded audits are described as bimodal/saturated near endpoints; silent-response misses + high-confidence misses + fragmentation + merging + low-IoU cases distinguished; flat threshold sweep checks are inspected; no claim smooth calibration drift; no restricted numeric probability quantiles + threshold numeric + metric results. (source: `audits/B4_WARMSTART...`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `reports/8/DIAGNOSTICS_DICE.json`, `reports/11`, `reports/PROGRESS.md`)
6. **Patient + slice heterogeneity**: per-patient recall variation + total-failure patients + influential-patient sensitivity + slice-density confounding + patient-macro vs pooled vs slice-level disagreements recorded; aggregate metrics hide per-patient failure; no patient identifier or patient-level numeric result reproduced. (source: `audits/B4_WARMSTART...`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `reports/8`, `reports/10`, `reports/11`, `reports/12`)
7. **Filters + matching tradeoffs**: IoU threshold checks + area/isolation FP filters + component filtering + matching-competition + fragmentation + high-confidence unmatched analyses inspected; filters can remove FP but also TP; matching sensitivity does not imply confirmatory matching threshold; results withheld. (source: `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/5/PROTOCOL_FREEZE.md`, `metrics.py`)
8. **Model contrasts**: B4 not consistently beating raw U-Net B6 on recall; B4 vs B1/B2/B4 mixed + vs B2 mixed; B4 advantage on Dice/precision/FP not necessarily recall; larger RF B4-LRF/B6-LRF no reproducible; B5 coherence inconclusive; no confirmatory standard-CNN + WSG contrast inside B1/B2/B4; results withheld. (source: `reports/10`, `reports/11`, `reports/12`, `reports/8`, `reports/BLOCKERS.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`, `experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z`)
9. **No remedy validated**: proposed CGF-PDO-Net, frame-PDO, coherence gating, HR residual, instance head, lesion-aware loss, receptive-field, filter, threshold, FP filter, B5, B6-LRF, or architecture change not confirmatory; synthetic-only checks are separate; no test. (source: `audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624`, `audits/B4_COLDSTART...`, `reports/12`, `reports/1`, `reports/BLOCKERS.md`, `reports/4`)

## Conclusion (one paragraph justifying the status)
Small-lesion diagnostics are **INCONCLUSIVE** for remedy or confirmatory improvement, but on-disk restricted exploratory audits provide calibrated negative diagnostic findings: small components are poorly detected in recorded checks, size cliffs + objective-metric mismatch + probability saturation + silent/missed + merged/fragmented + low-IoU responses + patient + slice heterogeneity are documented, and some claimed remedies are mixed or untested. Conservative reading keeps `INCONCLUSIVE` instead of `DISCOVERY` because no remedy was validated + no multi-seed + no test + no clinical + no confirmatory + restricted numeric results are withheld; instead of `NEGATIVE`, because proposed alternatives are not disproven + evidence is exploratory + mixed; instead of `NO-GO`, because it does not permanently prohibit future authorized work. Results are **withheld**. No clinical claim; no re-run; no new number.

## Limits (what this does NOT show)
- Results withheld; no restricted numeric, checkpoint, output, image, mask, patient id, patient-level, lesion-level, size-bin numeric, threshold numeric, probability numeric, FP, recall, Dice, precision, F1, runtime, or dataset-derived figure.
- No proof remedy would solve tiny lesions; no architecture causality; no multi-seed confirmatory; no test; no external validation; no clinical size category.
- No 3D lesion / FROC / AP / FP-scan / XS/S/M/L; no clinical/medical/prognosis/diagnosis claim.
- No disproof that instance head, coherence, RF, loss reweighting, frame-PDO, or `CGF-PDO-Net` would help; proposed remedies untested + not implemented + not confirmatory.
- No contradiction between verified numeric + restricted-withheld: only source-level verified vs suspected + verified vs confirmed language recorded; uncertainty + unverified items preserved; no invented claims.
- No editing generated artifacts; no restricted outputs committed; no checkpoints committed; no remote; no history rewrite.

## Sources
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/post_training_audit.json`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/size_bins.csv`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/threshold_sweep.csv`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/per_patient.csv`
- `synthetic_exp_clean/wsg/audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS/`
- `synthetic_exp_clean/wsg/audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554/`
- `synthetic_exp_clean/wsg/audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624/RESEARCH_REPORT.md`
- `synthetic_exp_clean/wsg/reports/8/DIAGNOSTICS_DICE.json`
- `synthetic_exp_clean/wsg/reports/8/DIAGNOSTICS_DICE_S345.json`
- `synthetic_exp_clean/wsg/reports/8/FULLVAL_DICE_8EP.json`
- `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_METRICS.json`
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md`
- `synthetic_exp_clean/wsg/reports/11/FULLVAL_CNN_UNET.json`
- `synthetic_exp_clean/wsg/reports/11/BENCHMARK_ANALYSIS.json`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_REPORT.md`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP.json`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/README.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md`
- `synthetic_exp_clean/wsg/reports/4/GATE.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/RESEARCH_FOUNDATION_V1.md`
- `synthetic_exp_clean/wsg/SPEC_v1.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics_agg.py`
- `synthetic_exp_clean/wsg/src/wsg/evaluate.py`
- `synthetic_exp_clean/wsg/scripts/post_training_audit.py`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z`
- Run ids `B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN`, `B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS`, `B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624`, `EXP-CNN-UNET-8EP`, `EXP-RF-LRF-20EP`
