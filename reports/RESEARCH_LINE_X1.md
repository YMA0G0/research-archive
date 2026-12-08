# Research Line: X1 Localization

## 1. Research question
Can X1 localization stages produce reliable localization evidence under the project's staged protocol?

## 2. Original hypothesis
Staged localization pipeline (A/B/C/D/E...) would produce traceable localization outputs.

## 3. Mathematical / computational formulation
Not reproduced in this package; stage implementation exists in source (`runs/x1_localization/x1.py`).

## 4. Architecture / algorithm
Stage-based execution scripts (`stage_a` ... `stage_e`/x1b-x1e folders) in source.

## 5. Experimental design
Staged runs with cached features/checks and smoke/full execution paths.

## 6. Data provenance
Source logs reference split SHA and dataset-derived feature caches; restricted-data context possible. No run artifacts included.

## 7. Actual execution status (source evidence)
- **Stage A:** executed. `runs/x1_localization/audit/stage_A.log` ends with `stage A done in 398.9s`.
- **Stage B smoke:** attempted and failed. `runs/x1_localization/x1b_baselines/smoke.log` shows `RuntimeError: The size of tensor a (271) must match the size of tensor b (256) ...` in `build_probe`/`stage_b`.
- **x1c/x1d/x1e:** directories exist but were empty of files in inspected snapshot.

## 8. Results
Stage A completed; Stage B smoke failed with shape mismatch; no verified outputs for x1c-x1e.

## 9. Negative / inconclusive findings
The line is not closed as successful. Prior claim "Stage B failed with dimension mismatch; C-F unexecuted" is partially supported (B failure evidence exists) but C-F wording was too strong because directories exist; better stated as "no completion/result artifacts verified".

## 10. Known limitations
No packaged outputs; no rerun; failure cause not fully debugged.

## 11. Reproducibility instructions
Not included in public candidate.

## 12. Current research status
**Partially executed / blocked; incomplete evidence.**
