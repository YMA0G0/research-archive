# B5 WSG + Coherence vs B4 — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: mathematical + synthetic Validated; restricted-data 1-seed exploratory pilot; mixed results; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Does adding B5 coherence features to WSG B4 improve lesion detection under a controlled paired comparison on restricted BrainMetShare TRAIN/VAL, while preserving the B5 mathematical formula + bounded gains + no-test discipline? Only one B5 seed completed; no confirmatory multi-seed claim. Results are withheld; method + status only. Conservative closure is `INCONCLUSIVE`.

## Method (what was actually implemented, with code paths)
- Frozen B5 spec in `synthetic_exp_clean/wsg/SPEC_v1.md`, `reports/1`, `DECISIONS.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`; B5 formula:
  `E_j = G_{σ_j} * u_j²`, `σ_j=cρ_j`, `C_j=u_j²/(E_j+ε)`, `R_j=E_j/(E_{j+1}+ε)`, `E_{J+1}=E_J`, `E_{J+1}=E_J`, `g̃_j=w_j^T[h; log(C_j+ε'); log(R_j+ε')]+b_j`, `γ_j=exp(β tanh(g̃_j))`, `β=ln3`, `γ∈[1/3,3]`, zero-init last layer; matching boundary; `c∈{1,2,3}` family; recorded `c=2`.
- Numpy verification `synthetic_exp_clean/wsg/src/wsg/coherence.py`; torch autograd `coherence_torch.py`; `CoherenceGain`; `WSGCoherenceModel` `baselines.py`; shared `layer_torch.py`, `bank.py`, `gain.py`, `unet.py`, `metrics*.py`, `train.py`, `evaluate.py`, `bootstrap.py`.
- Controlled protocol `reports/8/CONTROLLED_PROTOCOL.md`; baseline protocol matching B1/B2/B4 + B5 +coherence; source report `reports/11`? Conservative correction: B5 source is `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/`. Experiment id `B5_WSG_COHERENCE_vs_B4_20261128T040033Z`.
- Restricted real-data run scope recorded in source report: restricted BrainMetShare TRAIN63/VAL21; shared checksums referenced; no test; same loss + optimizer + schedule + epochs + augmentation + evaluation + metric + matching + prob threshold + lesion matching + patient cluster conditions recorded where present; `matching_iou` + prob + numeric not frozen; no restricted outputs reproduced.
- B4 paired baseline context: B4 `WSGModel`; B4 full-population/five-seed reports `reports/8`, `reports/11`, `reports/12`, `reports/7`; B4 in this B5 run paired seeds recorded. `B4 8257 params`; `B5 8265 params`; B5 `+8` coherence params source-recorded; no restricted numeric results reproduced.
- B5 evaluation output `evaluation/aggregate_metrics.json`, `paired_comparison.json`, `evaluation/*.json`, `diagnostics/`, `audit/coherence_audit.json`, `report/REPORT.md`, `report/runtime_memory.json`, `config.json`, `manifests/dataset_manifest.json`, `logs/`, `scripts/`, `checkpoints/`, `predictions/`; no restricted outputs copied.
- Synthetic verification `tests/test_phase1_frozen_spec.py`, `test_baselines.py`, `test_multichannel.py`, `test_finite_diff.py`, `test_integration.py`, `test_b5_baseline.py`, `test_obs_infrastructure.py`, `test_train_loss_option.py`, `test_repro.py`, `test_stats.py`; corrections `reports/1`, `reports/4`, `reports/BLOCKERS.md`, `reports/PROGRESS.md`, `reports/EXPERIMENT_LOG.md`.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/report/REPORT.md` | B5 vs B4 calibrated report; verdict insufficient seeds; deviations; one-seed mixed results; results withheld | Executed + recorded analysis |
| `.../evaluation/aggregate_metrics.json`, `paired_comparison.json`, `evaluation/*.json` | B4/B5 aggregate + paired source; results withheld | Executed restricted runs + analysis |
| `.../audit/coherence_audit.json` | Correctness checks for B5 coherence construction; source reports checks passed; no restricted numeric outputs reproduced | Executed audit |
| `.../diagnostics/` | Coherence coupling + saturation + spatial/patient + gain diagnostics; results withheld | Executed diagnostics |
| `.../report/runtime_memory.json`, `config.json`, `manifests/dataset_manifest.json`, `logs/`, `scripts/` | Runtime/memory + provenance + reproducibility; not reproduced numerically | Recorded artifacts |
| `wsg/SPEC_v1.md`, `reports/1/phase1_measured.json`, `reports/1/GATE.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `wsg/DECISIONS.md` | Frozen B5 spec + synthetic measured + OPEN numeric + proposed decisions | Implemented + tested synthetic checks |
| `wsg/src/wsg/coherence.py`, `coherence_torch.py`, `baselines.py`, `layer_torch.py`, `gain.py`, `bank.py`, `unet.py` | B5 math + implementation + integration | Implemented |
| `wsg/reports/8/CONTROLLED_PROTOCOL.md`, `reports/10`, `reports/11`, `reports/12`, `reports/BLOCKERS.md`, `reports/EXPERIMENT_LOG.md`, `reports/PROGRESS.md` | Controlled protocol + contrast + blockers + chronology | Implemented records; no re-run |
| `wsg/tests/` | Synthetic unit + autograd + regression + integration checks | Executed synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. B5 formula + implementation are mathematically + synthetically validated; no restricted numeric result is reproduced. Source reports record checks including unit-sum Gaussian, `σ_j`, `E/C/R`, `E_{J+1}=E_J`, concat order, zero-init `γ=1`, bounded `[1/3,3]`, `β=ln3`, matching boundary, no detach, finite gradients, bounded spatial + patient + coherence contribution. (source: `experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/report/REPORT.md`, `audit/coherence_audit.json`, `wsg/reports/1`, `wsg/src/wsg/coherence_torch.py`)
2. Controlled restricted-data pilot was run with B4 paired baseline + B5 +coherence; B4 paired context available; only 1 B5 paired seed completed; other B5 seeds recorded as not run / incomplete due resource limit; no test; no confirmatory. Results withheld. (source: `reports/12` contrast, `experiments/B5.../report/REPORT.md`, `evaluation/paired_comparison.json`, `reports/BLOCKERS.md`)
3. Source verdict calibrated: B5 comparable / slightly better on completed seed on pooled lesion-only metrics in recorded report, but mixed/patient/full-VAL/precision/FP results in recorded report; insufficient seeds; no multi-seed statistical claim. Results withheld. (source: `experiments/B5.../report/REPORT.md`, `evaluation/aggregate_metrics.json`, `evaluation/paired_comparison.json`, `reports/1/CORRECTION_CLAIM_LADDER.md`)
4. Coherence params/features are learned + non-negligible + spatially/patient varying in source diagnostics; saturation/coupling diagnostics recorded; mechanistic findings do not prove net task validity. Results withheld. (source: `experiments/B5.../diagnostics/`, `report/REPORT.md`, `evaluation/paired_comparison.json`, `wsg/reports/PROGRESS.md`)
5. Deviations + uncertainty preserved: matching + prob + numeric not frozen; val-loss convention; runtime/memory/OOM context; device/protocol deviations recorded; source says no silent rewriting; conservative note: any discrepancy not explicitly shown is unverified. (source: `experiments/B5.../report/REPORT.md`, `config.json`, `report/runtime_memory.json`, `reports/BLOCKERS.md`, `reports/5/PROTOCOL_FREEZE.md`)
6. Confirmatory status blocked: no TEST; no frozen numeric + human §2B + independent review + multi-seed + clinical; no `DISCOVERY`/`NEGATIVE` confirmatory upgrade. (source: `wsg/reports/BLOCKERS.md`, `reports/5/PROTOCOL_FREEZE.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `experiments/B5.../report/REPORT.md`)

## Conclusion (one paragraph justifying the status)
B5 closes as **INCONCLUSIVE**. It has `Implemented`, `Executed`, and `Validated` B5 coherence mathematics + synthetic mechanics + a restricted-data one-seed paired pilot vs B4, and recorded diagnostics show coherence features are used, but insufficient seeds + mixed patient/full-VAL + precision/FP + recall/Dice tradeoffs + unmet confirmatory gates prevent claiming B5 improves B4. Source-reported narrow one-seed pooled positives are not converted into `DISCOVERY`; source-reported mixed findings are not converted into `NEGATIVE`. Results are **withheld**. No restricted number, output, checkpoint, image, mask, patient id, or patient-level detail is reproduced. No clinical claim; no re-run; no test.

## Limits (what this does NOT show)
- Results withheld; no restricted numeric, checkpoint, output, image, mask, patient id, patient-level, diagnostic numeric, lesion-size numeric, runtime numeric, or patient-cluster numeric.
- No multi-seed reproducibility; only 1 B5 paired seed recorded complete; no target 5-seed B5; no confirmatory statistical test; no alpha; no margin.
- No proof coherence causes improvement; mechanistic activation + mixed outcomes + correlations not causality.
- No full-VAL confirmatory + FP-scan + XS/S/M/L + 3D/FROC + clinical; no test; no external validation.
- No confirmatory `c`, `ε`, `ε'`, `σ`, `J`, `ρ_0`, `sbar`, `matching`, `threshold`, `numeric`, `independent`, `human` approvals.
- No claim B5 disproves B4; mixed one-seed results are not robust negative.

## Sources
- `synthetic_exp_clean/wsg/SPEC_v1.md`
- `synthetic_exp_clean/wsg/DECISIONS.md`
- `synthetic_exp_clean/wsg/reports/1/GATE.md`
- `synthetic_exp_clean/wsg/reports/1/phase1_measured.json`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md`
- `synthetic_exp_clean/wsg/reports/3/GATE.md`
- `synthetic_exp_clean/wsg/reports/4/GATE.md`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/report/REPORT.md`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/report/runtime_memory.json`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/evaluation/aggregate_metrics.json`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/evaluation/paired_comparison.json`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/audit/coherence_audit.json`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/diagnostics/`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/config.json`
- `synthetic_exp_clean/wsg/experiments/B5_WSG_COHERENCE_vs_B4_20261128T040033Z/manifests/dataset_manifest.json`
- `synthetic_exp_clean/wsg/src/wsg/coherence.py`
- `synthetic_exp_clean/wsg/src/wsg/coherence_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/gain.py`
- `synthetic_exp_clean/wsg/src/wsg/bank.py`
- `synthetic_exp_clean/wsg/tests/test_phase1_frozen_spec.py`
- `synthetic_exp_clean/wsg/tests/test_baselines.py`
- `synthetic_exp_clean/wsg/tests/test_multichannel.py`
- `synthetic_exp_clean/wsg/tests/test_finite_diff.py`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/reports/8`, `reports/11`, `reports/12`, `reports/10`
- Run id `B5_WSG_COHERENCE_vs_B4_20261128T040033Z`
