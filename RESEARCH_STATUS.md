# Research Status (Calibrated)

This document replaces overconfident/contradicted closure claims from the previous staging package. Status labels are evidence-calibrated.

## Status vocabulary

- **Implemented**: code/spec exists.
- **Software-tested**: relevant automated tests passed in a recorded environment.
- **Executed (evidence present)**: run logs/artifacts indicate execution occurred.
- **Partially verified**: some claims are directly evidenced; others are not.
- **Not validated**: no adequate evidence for the claim.
- **Abandoned / NO-GO (design)**: design decision stopped progression.
- **Unresolved**: evidence insufficient or permission/decision unresolved.

## Summary

| Research line | Final status | Evidence confidence | What is safely supported | Main limitation |
|---|---|---:|---|---|
| PDO-lesion synthetic pilot | Implemented; software-tested; synthetic-pilot evidence partially verified | Medium | Source package + tests exist; `94 passed` pytest in v2 and source audit runs; synthetic configs present. | No clinical validation; broad scientific claims must not be generalized beyond evidenced synthetic scope. |
| Skiplab utilities subset | Implemented; limited verification | Low-Medium | Generic utility code (`losses.py`, `model.py`, `stats_exact.py`) included. | No end-to-end benchmark validation in this release; excluded data-coupled modules (`features.py`, `metrics.py`, `data.py`). |
| PDOV3 documentary subset | Historical/documentary only | Low | Docs/metadata included after sanitization. | No runnable/validated reconstruction pipeline included; decompiler/disassembly scripts excluded. |
| LessIO legacy line | Archived exploratory; design NO-GO documented; synthetic scripts/results exist in source | Medium | `GO_NO_GO.md` and decision/protocol docs exist in source; `synth_results.json` exists in source; sanitized config/README included. | No permission-cleared BrainMetShare experimental evidence released; no validated performance claim. |
| WSG clean-line | Implemented code; execution evidence present in source; scientific outcome unverified for release | Medium | Source contains scripts/configs and run output dirs/checkpoints/log summaries (e.g., B4 cold/warm runs). | Runs are not included; BrainMetShare provenance/permission unresolved; prior "no experiments executed" claim was false. |
| X1 localization | Partially executed; incomplete/blocked evidence | Medium | Stage A log shows `stage A done in 398.9s`; `x1b_baselines/smoke.log` shows a shape-mismatch failure during Stage B smoke. `x1c/x1d/x1e` dirs exist but empty of result files in source snapshot inspected. | No complete Stage B-F validated results; prior "C-F unexecuted" was too strong/ambiguous. |
| SPRH | Abandoned/blocked; mechanism-level code issues evidenced | Medium | Prereg draft contains 12 "RESEARCHER DECISION REQUIRED" fields; decision-resolution doc contains 9 numbered decisions; code shows scalar full-feature probe broadcast and control-variant handling concerns. | Historical outcomes not rerun; no authorized/validated training campaign. |
| Hyper-Head | Incomplete/abandoned; code-level gate defects evidenced | Low-Medium | `runs/hyper_head/phase0.py` shows test-threshold selection on evaluated negatives and bootstrap loop ignoring sampled patient IDs. | Cited historical numeric CI values were not re-derived here; no complete validated Phase 1. |
| Microlocal experiments | Mixed/partially verified in source; not publicly packaged | Low-Medium | Source contains microlocal scripts/reports and some run artifacts (e.g., ERF/missed-decomp/probs-sweep files). | Mixed BrainMetShare dependency and uncurated provenance; not included in v2 public tree. |

## Line-specific notes

### PDO-lesion synthetic pilot
- **Verified now:** `PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion` => `94 passed, 7 warnings in 7.13s` (v2 copy).
- **Not claimed:** clinical performance, real-MRI generalization, or causal superiority beyond evidenced synthetic tests.

### WSG clean-line
- **Evidence observed (source, read-only):** `synthetic_exp_clean/wsg/` contains scripts/configs/outputs; B4 summaries exist (`final_summary.json`) with recorded metrics/config metadata.
- **Calibration:** execution evidence exists, but outputs are not redistributed and were not independently validated end-to-end in this audit; no publication-grade result claim is made.

### X1 localization
- **Evidence observed:** `runs/x1_localization/audit/stage_A.log` records Stage A completion (398.9s). `runs/x1_localization/x1b_baselines/smoke.log` records `RuntimeError: The size of tensor a (271) must match the size of tensor b (256)...` during `stage_b`.
- **Calibration:** Stage A executed; Stage B smoke failed; x1c/x1d/x1e directories exist but no files were found.

### SPRH
- **Evidence observed:** `PREREG_SPRH_PHASE3_DRAFT.md` has 12 `RESEARCHER DECISION REQUIRED` fields; `SPRH_PHASE3_DECISION_RESOLUTION.md` has 9 numbered decisions. `skiplab/probes_sprh.py` full-feature probe broadcasts a single scalar prediction spatially; `run_sprh.py` control handling is consistent with previously reported control-application defect risk.
- **Calibration:** mechanism/pre-registration blockers are evidenced; historical numeric outcomes are not rerun.

### Hyper-Head
- **Evidence observed:** `runs/hyper_head/phase0.py` sets threshold from test negatives (`thr = ... sorted neg ...`) and bootstrap loop computes `subset_neg_frac = float(np.mean(recalls))` without using sampled patient IDs.
- **Calibration:** gate/metric defects are evidenced at code level; prior specific CI numbers are treated as unverified unless reproduced.

### LessIO
- **Evidence observed:** `synthetic_exp_lessio/GO_NO_GO.md` is NO-GO for implementation; `DECISION_LOG.md` records Stage 2 in progress historically; `synth_results.json` exists.
- **Calibration:** design NO-GO and synthetic artifacts exist; no validated BrainMetShare experimental claim is released.

## WSG closure lines (2026-12-09, evidence-calibrated)

No new experiments were run. Restricted-data lines are method + status + `results withheld`.

| line | status | evidence level | data class | one-sentence conclusion | source |
|---|---|---|---|---|---|
| WSG Research Foundation & Mathematical Formulation | INCONCLUSIVE | mathematical formulation established; synthetic checks Validated; empirical/clinical hypotheses unverified | synthetic | Central image-conditioned PDO question + H1–H5 + evidence hierarchy are formulated + synthetic checks recorded, but confirmatory medical impact remains unproven. | `reports/closure/wsg-foundation-question.md` |
| WSG Phase 0 Infrastructure | DISCOVERY | Implemented + Executed + Validated software infrastructure; synthetic checks; no clinical evidence | synthetic | Reproducibility, splitting/leakage checks, logging, lesion metadata, metrics, and synthetic tests are implemented + verified infrastructure, not scientific or clinical proof. | `reports/closure/wsg-phase0-infrastructure.md` |
| WSG Phase 1 Frozen Specification & Synthetic Mathematical Verification | DISCOVERY | synthetic mathematical verification PASS; conditional properties; confirmatory real-data evidence absent | synthetic | Concrete Construction C WSG-F operator + boundary + bounded-gain + wavelet + coherence checks passed synthetically with listed conditions + OPEN numeric fields. | `reports/closure/wsg-phase1-math-spec.md` |
| WSG Phase 3/4 Synthetic Mechanism Verification | INCONCLUSIVE | Implemented + Executed + Validated synthetic software/mechanism checks; no real-data or clinical evidence | synthetic | B1–B7 + Construction C + WSG-F/WSG-N + B5 + U-Net + metrics + reproducibility checks passed synthetic checks, but real-data/clinical mechanism remains unproven. | `reports/closure/wsg-synthetic-mechanism-verification.md` |
| BrainMetShare Phase 2 Real TRAIN/VAL Data Audit | INCONCLUSIVE | Executed + Validated restricted-data TRAIN/VAL audit infrastructure; results withheld | restricted-withheld | Restricted TRAIN/VAL audit + split + patient inclusion + no-TEST + protocol safeguards are recorded; clinical/performance conclusions remain out + results are withheld. | `reports/closure/wsg-phase0-data-audit.md` |
| WSG BCE Collapse Harness | INCONCLUSIVE | restricted-data exploratory evidence; collapse observed; causal factor not isolated; results withheld | restricted-withheld | BCE-only recorded runs collapsed as reported, but loss/epochs/population/optimization causes + alternative losses are not isolated + restricted results are withheld. | `reports/closure/wsg-bce-collapse-harness.md` |
| Controlled Soft-Dice B1/B2/B4, 2 Paired Seeds | INCONCLUSIVE | exploratory restricted-data comparison; 2 paired seeds; mixed patient-level + influential-patient sensitivity; results withheld | restricted-withheld | Two-seed B1/B2/B4 exploratory soft-Dice findings are supportive in narrow pooled readings but mixed + not confirmatory + restricted numeric results are withheld. | `reports/closure/wsg-controlled-dice-b1b2b4.md` |
| Five-Seed B1/B2/B4 Architecture + Evaluation Audit | INCONCLUSIVE | exploratory restricted-data audit; 5 paired seeds; mixed + hypothesis-generating; results withheld | restricted-withheld | Five-seed reconciliation strengthens calibrated B1/B2/B4 findings but leaves patient-level + lesion-size + influential-patient + baseline + confirmatory questions mixed + restricted results are withheld. | `reports/closure/wsg-controlled-dice-5seed-audit.md` |
| Controlled Standard Raw CNN B6, 5 Seeds, Soft Dice | INCONCLUSIVE | exploratory restricted-data benchmark; protocol-matched 5 seeds; descriptive paired checks; mixed results; results withheld | restricted-withheld | B6 raw U-Net comparison vs B4/B1/B2 records B4–B6 Dice + recall + FP patterns as mixed + collapse-confounded + not confirmatory + restricted results are withheld. | `reports/closure/wsg-cnn-benchmark-b6.md` |
| Larger Receptive Field B4-LRF / B6-LRF, 20ep, 5 Seeds | INCONCLUSIVE | exploratory restricted-data controlled arm; no reproducible improvement; collapse + param confounds; results withheld | restricted-withheld | Simple receptive-field increases show no reproducible B4/B6 improvement in recorded 20-epoch 5-seed arm; mixed + collapse + param confounds remain + results are withheld. | `reports/closure/wsg-larger-receptive-field.md` |
| B5 WSG + Coherence vs B4 | INCONCLUSIVE | mathematical + synthetic Validated; restricted-data 1-seed exploratory pilot; mixed results; results withheld | restricted-withheld | B5 coherence is implemented + checked synthetic + run one restricted paired seed vs B4, but insufficient seeds + mixed results + unmet gates leave improvement unproven + results are withheld. | `reports/closure/wsg-coherence-b5.md` |
| B4/B5 Long-Horizon Coldstart + Warmstart | INCONCLUSIVE | restricted-data single-seed long-horizon outputs + read-only audits; partial + failed + incomplete; results withheld | restricted-withheld | B4/B5 90-epoch + warmstart + retry + forensic outputs are inspected but remain partial + single-seed + non-confirmatory + restricted results are withheld. | `reports/closure/wsg-longrun-b4-b5.md` |
| Confirmatory Governance / Frozen Evaluation Readiness | NO-GO | implemented + tested infrastructure; protocol proposed; confirmatory execution blocked; no confirmatory result | public-safe | Confirmatory readiness fails on unfrozen numeric + protocol + matching + endpoint + statistical fields, unmet human + independent + test + compute + authorization gates, and sealed TEST. | `reports/closure/wsg-frozen-eval-governance.md` |
| WSG Real-Data Phase 6 Pilot B1–B7 | INCONCLUSIVE | exploratory restricted-data pilot + corrections + later full-population context; results withheld | restricted-withheld | Original B1–B7 pilot did not show B4 superiority + sample-count correction + later exploratory evidence remain mixed + insufficient + confirmatory-incomplete + restricted results are withheld. | `reports/closure/wsg-real-data-pilot.md` |
| Small-Lesion Diagnostic Analysis | INCONCLUSIVE | restricted-data exploratory forensic diagnostics; verified failure modes + suspected causes; no remedy validated; results withheld | restricted-withheld | Recorded diagnostics identify small-lesion + size + objective + saturation + heterogeneity + merging failure modes but no remedy or confirmatory improvement is validated + restricted results are withheld. | `reports/closure/wsg-small-lesion-diagnostics.md` |
