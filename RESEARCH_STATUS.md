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
