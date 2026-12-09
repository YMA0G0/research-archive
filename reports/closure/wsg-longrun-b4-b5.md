# B4/B5 Long-Horizon Coldstart + Warmstart — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: restricted-data single-seed long-horizon outputs + read-only audits; partial + failed + incomplete items; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
What can be concluded from on-disk B4/B5 90-epoch coldstart + B4 warmstart runs, including `B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01`, forensic analyses, and post-training diagnostics? Which runs are complete, partial, failed, retried, verified, or unverified, and what clinical/confirmatory conclusions remain unsupported? Results are withheld per restricted-data rules.

## Method (what was actually implemented, with code paths)
- Run output inspection only (no re-run; no checkpoint/prediction/figure/metric restricted output copied). Runs inspected:
  - `B4_COLDSTART_E0_TO_E90_SEED20261127`
  - `B4_WARMSTART_E20_TO_E90_SEED20261127`
  - `B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01`
  - `B5_COLDSTART_E0_TO_E90_SEED20261127`
- Launcher `synthetic_exp_clean/wsg/scripts/run_b4_observable.py`; baseline `B4` `WSGModel`; B5 `WSGCoherenceModel`; `wsg/src/wsg/train.py`, `evaluate.py`, `metrics.py`, `metrics_agg.py`, `frozen_eval.py`, `repro.py`, `bootstrap.py`, `baselines.py`, `layer_torch.py`, `gain.py`, `bank.py`, `coherence*.py`, `unet.py`.
- Config fields recorded if present: full restricted TRAIN63/VAL21; shared checksums; epochs; seed; model; loss `dice`; optimizer; LR; wd; batch; shuffle; checkpoint + warmstart + `source_checkpoint_sha256`; `test_access=false`; `warm_start`; `boundary`; `J`, `ρ_0`, `base_width`, `depth`, `normalization`; `provenance`. Original warmstart `B4_WARMSTART...` lacks recorded `summaries/` on disk in inspected state; `RETRY01` has summaries; conservative note.
- Outputs inspected when present: `metadata.json`, `config.json`, `environment.json`, `history.csv`, `events.jsonl`, `logs/`, `summaries/final_summary.json`, `checkpoint_manifest.json`, `output_manifest.json`, `figures/`, `qualitative/`, `checkpoints/`, `predictions/`. Restricted outputs not copied.
- Audits inspected:
  - `B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS`
  - `B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`
  - `B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN`
  - `RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624`
- Audit contents inspected when present: `REPORT.md`, `post_training_audit.json`, `size_bins.csv`, `threshold_sweep.csv`, `per_patient.csv`, hashes, tables, figures, scripts, `tmp`, `data`, `.mplconfig`, `coherence_audit` if present; no restricted details reproduced.
- Post-training audit `synthetic_exp_clean/wsg/scripts/post_training_audit.py`; diagnostic `synthetic_exp_clean/wsg/scripts/diagnose_dice_checkpoints.py`; evaluation `evaluate_full_val_checkpoints.py`; analysis `analyze_full_population.py`, `analyze_controlled_dice.py`, `diagnose_dice_checkpoints.py`.
- Conservative correction: earlier separate reports `B4_COLDSTART...`, `B4_WARMSTART...`, `B5...` are run outputs, not automatically confirmatory evidence; no test access in recorded `test_access` fields + repo notes.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/` | Coldstart B4 long-horizon outputs + summaries + history + events + logs + checkpoint manifests; results withheld | Executed restricted run; output inspected |
| `outputs/B4_WARMSTART_E20_TO_E90_SEED20261127/` | Warmstart output dir; `summaries/` absent in inspected state; partial/unverified outputs; results withheld | Executed or partial restricted run; output inspected |
| `outputs/B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/` | Retry outputs + summaries + history + events + logs + checkpoint/output manifests; results withheld | Executed restricted retry; output inspected |
| `outputs/B5_COLDSTART_E0_TO_E90_SEED20261127/` | B5 coldstart outputs + summaries + history + events + logs + checkpoint/output manifests; results withheld | Executed restricted run; output inspected |
| `audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS/` | Cold vs warm + forensic + reconciliation + miss/size/patient/slice analyses; results withheld | Executed read-only audit |
| `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554/` | Independent recomputation + discrepancy register + size + IoU + FP + misses + patient + slice + paired checks; results withheld | Executed read-only verification audit |
| `audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/` | Final VAL diagnostic: probability, threshold, size, patient, objective-metric, miss + suspected/confirmed items; results withheld | Executed read-only diagnostic audit |
| `audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624/` | Read-only architectural/mathematical investigation; hypotheses/proposed remedies not confirmatory | Implemented analysis; no re-run |
| `outputs/B4_*_COLDSTART...`, `outputs/B5...`, `checkpoints/`, `predictions/`, `figures/`, `qualitative/` | Restricted generated outputs; not reproduced | Executed artifacts; not copied |
| `scripts/run_b4_observable.py`, `scripts/post_training_audit.py`, `scripts/diagnose_dice_checkpoints.py`, `src/wsg/`, `tests/` | Code + verification infrastructure | Implemented + tested synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. Four named long-horizon run outputs exist + inspected; outputs are restricted; results withheld. `B4_COLDSTART_E0_TO_E90_SEED20261127`, `B4_WARMSTART_E20_TO_E90_SEED20261127`, `B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01`, `B5_COLDSTART_E0_TO_E90_SEED20261127`. (source: `synthetic_exp_clean/wsg/outputs/`, run ids listed above)
2. `B4_COLDSTART...` records completed epochs + aggregate scalar summaries + checkpoint/output manifests + history + events + logs; outputs withheld; no best-epoch confirmatory selection evidence in recorded fields unless source explicitly records it. (source: `outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/summaries/`, `metadata.json`, `history.csv`, `events.jsonl`, `logs/`)
3. Original `B4_WARMSTART_E20_TO_E90_SEED20261127` is incomplete in inspected state: no recorded `summaries/final_summary.json`, `checkpoint_manifest`, `output_manifest`, or `history.csv` listed; `events.jsonl`, `logs`, `metadata`, `figures`, `qualitative`, `checkpoints`, `config`, `environment` inspected when present; no claim it succeeded cleanly. `RETRY01` exists as a separate retry output with summaries + history + manifests; source checkpoint provenance recorded if present. (source: `outputs/B4_WARMSTART_E20_TO_E90_SEED20261127/`, `outputs/B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/`, `metadata.json`, `summaries/`, `logs/`)
4. Warmstart vs coldstart cannot be reduced to a pure initialization ablation from inspected evidence; source forensic report says separate lineage, checkpoint provenance, recorded epoch ranges, optimizer/checkpoint details, possible confounds; paired findings descriptive not causal; results withheld. (source: `audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `metadata.json`, `reports/BLOCKERS.md`, `reports/PROGRESS.md`)
5. `B5_COLDSTART...` outputs inspected + restricted; no claim B5 confirmatory because no test + no multi-seed + numeric/protocol not frozen + restricted numeric results withheld; contrast `B5_WSG_COHERENCE_vs_B4...` separate. (source: `outputs/B5_COLDSTART_E0_TO_E90_SEED20261127/`, `experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z`, `reports/BLOCKERS.md`)
6. Forensic + diagnostic audits are read-only + restricted; they identify verified synthetic observations + suspected causes + unresolved questions + proposed remedies; proposed `CGF-PDO-Net` / instance / loss / frame ideas are not implemented + validated confirmatory findings. (source: `audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624`, `audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554`, `audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`)
7. Failed + partial + incomplete + unverified items recorded conservatively; no failed-run hiding; no test; no clinical; no restricted result reproduced; where source doesn't establish `global_step`, warmstart `E1–E20`, first attempt outcome, or exact runtime, mark unverified rather than inventing. (source: `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`, `metadata.json`, `events.jsonl`, `logs/`)

## Conclusion (one paragraph justifying the status)
The long-horizon B4/B5 line is **INCONCLUSIVE**. On-disk runs + audits provide rich restricted exploratory evidence + verified diagnostic structure, including coldstart + warmstart + retry + B5 outputs + independent reconciliation + small-lesion analysis, but they do not establish confirmatory improvement, causal warmstart/coldstart equivalence, clinical utility, or test-set validity. Partial outputs + missing summaries + unrecorded fields + single-seed restricted scope + unmet numeric/protocol/human/test gates require conservative `INCONCLUSIVE`, not `DISCOVERY`, `NEGATIVE`, or `NO-GO`. Results are **withheld**. No restricted numeric, output, checkpoint, image, mask, patient id, patient-level detail, prediction, or dataset-derived figure is reproduced.

## Limits (what this does NOT show)
- Results withheld; no restricted metric, output, checkpoint, prediction, image, mask, patient id, patient-level, lesion-level, slice-level, patient-cluster, size-bin, threshold, or dataset-derived figure.
- No confirmatory multi-seed testing; no test; no clinical/medical claim; no external validation; no human §2B + numeric + protocol + independent confirmatory review.
- No pure causal ablation between coldstart + warmstart + retry unless separate checkpoint + optimizer + schedule + lineage controls are recorded; no confirmatory warmstart vs coldstart conclusion.
- No proof proposed remedies work; no new experiments; no re-run; no new numbers; no editing generated artifacts.
- No 3D/FROC + XS/S/M/L + FP-scan + clinical size + full confirmatory claim.
- Uncertainty explicitly preserved; unverified fields are not invented; conservative choice noted.

## Sources
- `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/`
- `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/metadata.json`
- `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/summaries/final_summary.json`
- `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/summaries/checkpoint_manifest.json`
- `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/summaries/output_manifest.json`
- `synthetic_exp_clean/wsg/outputs/B4_WARMSTART_E20_TO_E90_SEED20261127/`
- `synthetic_exp_clean/wsg/outputs/B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/`
- `synthetic_exp_clean/wsg/outputs/B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/summaries/`
- `synthetic_exp_clean/wsg/outputs/B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/metadata.json`
- `synthetic_exp_clean/wsg/outputs/B5_COLDSTART_E0_TO_E90_SEED20261127/`
- `synthetic_exp_clean/wsg/outputs/B5_COLDSTART_E0_TO_E90_SEED20261127/summaries/`
- `synthetic_exp_clean/wsg/audits/B4_COLDSTART_E0_TO_E90_SEED20261127_FORENSIC_ANALYSIS/`
- `synthetic_exp_clean/wsg/audits/B4_COLDSTART_FORENSIC_VERIFICATION_AUDIT_20261129T0554/`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/REPORT.md`
- `synthetic_exp_clean/wsg/audits/B4_WARMSTART_E20_TO_E90_SEED20261127_POSTTRAIN/post_training_audit.json`
- `synthetic_exp_clean/wsg/audits/RESEARCH_ARCH_INVESTIGATION_PDO_SMALL_LESION_20261129T0624/`
- `synthetic_exp_clean/wsg/scripts/run_b4_observable.py`
- `synthetic_exp_clean/wsg/scripts/post_training_audit.py`
- `synthetic_exp_clean/wsg/scripts/diagnose_dice_checkpoints.py`
- `synthetic_exp_clean/wsg/src/wsg/train.py`
- `synthetic_exp_clean/wsg/src/wsg/evaluate.py`
- `synthetic_exp_clean/wsg/src/wsg/frozen_eval.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics_agg.py`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z`
