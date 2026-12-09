# BrainMetShare Phase 2 Real TRAIN/VAL Data Audit — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: Executed + Validated restricted-data TRAIN/VAL audit infrastructure; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Was a real-data BrainMetShare TRAIN/VAL audit performed with TEST sealed, patient-level split verified, restricted payloads protected, and reproducibility checks recorded? Or was only infrastructure prepared? This report records method + status only; results are withheld per restricted-data rules, and no restricted metric, image, mask, patient identifier, checkpoint, run output, or patient-level detail is reproduced.

## Method (what was actually implemented, with code paths)
- Real-data Phase-2 audit: `synthetic_exp_clean/wsg/scripts/run_phase2_data_audit.py`.
- Read-only NIfTI/image-mask reading through `synthetic_exp_clean/wsg/src/wsg/nifti.py`; data loading/splitting through `synthetic_exp_clean/wsg/src/wsg/realdata.py`, `data.py`.
- Split reuse + verification `synthetic_exp_clean/wsg/outputs/phase0/split.json`, `phase0_summary.json`, `synthetic_exp_clean/wsg/docs/DATASET_METADATA.md`; patient-level; no slice-level splitting; no leakage; checksums; no test ids/payloads/metrics/selection.
- TRAIN/VAL lesion metadata (TRAIN/VAL only): `synthetic_exp_clean/wsg/outputs/phase0/lesions_train_val.csv`, `synthetic_exp_clean/wsg/src/wsg/metrics.py`.
- Patient inclusion audit + regression correction `synthetic_exp_clean/wsg/scripts/audit_patient_inclusion.py`, `tests/test_full_population_inclusion.py`, `reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `reports/7/patient_inclusion_report.json`.
- Protocol/authorization `synthetic_exp_clean/wsg/reports/2/GATE.md`, `PROTOCOL_DECISIONS.md`, `reports/CORRECTION_REAL_DATA_AUTH.md`, `reports/CORRECTION_DECISIONS_DBB.md`, `reports/1/CORRECTION_REAL_DATA_AUTH.md` if present; conservative correction cites `synthetic_exp_clean/wsg/reports/CORRECTION_REAL_DATA_AUTH.md`.
- Gate + aggregate output `synthetic_exp_clean/wsg/reports/2/phase2_data_audit.json`, `reports/2/GATE.md`.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `wsg/reports/2/GATE.md` | Phase-2 PASS; TEST sealed; split verified; no leakage; results withheld | Recorded verdict |
| `wsg/reports/2/phase2_data_audit.json` | Aggregate-only audit output; restricted results not reproduced | Executed output |
| `wsg/reports/2/PROTOCOL_DECISIONS.md` | Protocol decisions; unresolved numeric items not invented | Implemented |
| `wsg/reports/CORRECTION_REAL_DATA_AUTH.md` | TRAIN/VAL authorized; TEST not; no test reading/metrics/selection; honesty corrections | Implemented correction |
| `wsg/docs/DATASET_METADATA.md` | Dataset card + split + checksum + conservation; no restricted payload details reproduced | Implemented |
| `wsg/outputs/phase0/split.json` | Patient-level split; test sealed; `rederived_identically`; checksum; no overwrite | Executed artifact |
| `wsg/outputs/phase0/lesions_train_val.csv` | TRAIN/VAL lesion metadata; results withheld | Executed artifact |
| `wsg/outputs/phase0/phase0_summary.json` | `split_disjoint`, `split_reproducible`, `test_payloads_untouched`, `lesion_bins_conserved`; results withheld | Executed output |
| `wsg/reports/7/patient_inclusion_report.json`, `CORRECTION_SAMPLE_COUNT_DISCREPANCY.md` | No silent patient filtering + prior sample-count correction; no test; results withheld | Executed + corrected |
| `wsg/scripts/`, `wsg/src/wsg/`, `wsg/tests/` | Code + synthetic regression verification paths | Implemented + tested synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. Real-data BrainMetShare TRAIN+VAL audit was performed read-only, not merely infrastructure prepared; results are withheld. (source: `synthetic_exp_clean/wsg/reports/2/GATE.md`, `phase2_data_audit.json`)
2. Splitting policy is patient-level; reproducible seeded permutation; checksums recorded; no leakage/overlap; no silent patient filtering; results withheld. (source: `wsg/docs/DATASET_METADATA.md`, `wsg/outputs/phase0/split.json`, `wsg/reports/2/GATE.md`, `wsg/reports/7`)
3. TEST remains sealed; TEST ids, images, masks, labels, metrics, patient-level data, TEST-derived quantities are not accessed/reported; TEST counts are not treated as TEST contents. (source: `wsg/reports/2/GATE.md`, `wsg/reports/CORRECTION_REAL_DATA_AUTH.md`)
4. Technical integrity checks implemented/executed for TRAIN/VAL: shape match; image/mask shape; spacing; mask labels; image finiteness; no data mutation; aggregate-only outputs; results withheld. (source: `wsg/scripts/run_phase2_data_audit.py`, `wsg/reports/2/phase2_data_audit.json`)
5. Lesion metadata + conservation implemented + checked for TRAIN/VAL; no clinical cutoff invented; results withheld. (source: `wsg/docs/DATASET_METADATA.md`, `wsg/outputs/phase0/lesions_train_val.csv`, `wsg/reports/2/GATE.md`)
6. Prior sample-count discrepancy corrected; `slice_cap=None`; `patient_inclusion_report`; regression tests; independent review; historical artifacts preserved; results withheld. (source: `wsg/reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`, `wsg/reports/7/patient_inclusion_report.json`, `wsg/tests/test_full_population_inclusion.py`, commit `97fc7c2`)
7. No PHI, patient identifier, checkpoint, raw patient data, image, mask, patient-level, restricted metric, or run output is reproduced. (source: `wsg/reports/2/GATE.md`, `wsg/reports/CORRECTION_REAL_DATA_AUTH.md`, `wsg/reports/2/PROTOCOL_DECISIONS.md`)

## Conclusion (one paragraph justifying the status)
This line is **INCONCLUSIVE** for any clinical or performance conclusion, but data-audit + split + patient-inclusion + lesion-metadata + no-TEST + protocol safeguards are `Implemented`, `Executed`, and `Validated` in repo evidence, with restricted results **withheld**. Conservative calibration does not convert infrastructure `PASS` into `DISCOVERY` about medical findings or model improvement. Confirmatory freezing remains unmet. No re-run; no new number; no restricted output reproduced.

## Limits (what this does NOT show)
- Results withheld; no restricted metric, image, mask, checkpoint, run output, patient identifier, patient-level detail, or dataset-derived numeric finding.
- No TEST identity, image, mask, label, metric, or TEST-derived quantity; TEST SEALED.
- No downstream model performance; data audit only.
- No clinical correctness of lesion labels/spacing/diagnosis/prognosis/size claims.
- No confirmatory numeric + protocol + independent + test + clinical evidence.
- Uncertainty preserved; unresolved provenance + wording not invented.

## Sources
- `synthetic_exp_clean/wsg/reports/2/GATE.md`
- `synthetic_exp_clean/wsg/reports/2/phase2_data_audit.json`
- `synthetic_exp_clean/wsg/reports/2/PROTOCOL_DECISIONS.md`
- `synthetic_exp_clean/wsg/reports/CORRECTION_REAL_DATA_AUTH.md`
- `synthetic_exp_clean/wsg/reports/CORRECTION_DECISIONS_DBB.md`
- `synthetic_exp_clean/wsg/docs/DATASET_METADATA.md`
- `synthetic_exp_clean/wsg/outputs/phase0/split.json`
- `synthetic_exp_clean/wsg/outputs/phase0/phase0_summary.json`
- `synthetic_exp_clean/wsg/outputs/phase0/lesions_train_val.csv`
- `synthetic_exp_clean/wsg/scripts/run_phase2_data_audit.py`
- `synthetic_exp_clean/wsg/scripts/audit_patient_inclusion.py`
- `synthetic_exp_clean/wsg/reports/7/patient_inclusion_report.json`
- `synthetic_exp_clean/wsg/reports/7/CORRECTION_SAMPLE_COUNT_DISCREPANCY.md`
- Commit `97fc7c2`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_REAL_DATA_AUTH.md` if present
- `synthetic_exp_clean/wsg/reports/2/CORRECTION_REAL_DATA_AUTH.md` if present
