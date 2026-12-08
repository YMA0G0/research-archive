# Research Line: SPRH

## 1. Research question
Can SPRH probes/training/evaluation produce valid lesion-level localization/performance evidence?

## 2. Original hypothesis
Not validated as successful in available evidence.

## 3. Mathematical / computational formulation
Probe implementation includes full-feature linear probe broadcasting a scalar over spatial dimensions (`skiplab/probes_sprh.py`, `FullFeatureProbe.forward`) and MLP variants.

## 4. Architecture / algorithm
`run_sprh.py` orchestrates feature loading, target construction, probe creation/training/evaluation, and control variants.

## 5. Experimental design
Planned/performed in source workspace; preregistration/decision documents indicate unresolved decisions.

## 6. Data provenance
Source context includes restricted dataset usage; no SPRH run artifacts are included.

## 7. Actual execution status (evidence observed)
- `PREREG_SPRH_PHASE3_DRAFT.md`: 12 `RESEARCHER DECISION REQUIRED` fields.
- `SPRH_PHASE3_DECISION_RESOLUTION.md`: 9 numbered decision sections.
- Code evidence: full-feature probe returns scalar broadcast spatially; control variant creation exists in `run_sprh.py` / `create_control_variant` in `skiplab/probes_sprh.py`.

## 8. Results
No rerun. Historical claims (e.g., exact AUC collapse values) are not revalidated here; mechanism-level risk is evidenced by code inspection.

## 9. Negative / inconclusive findings
Pre-registration/decision closure incomplete; control application and metric validity concerns remain unresolved.

## 10. Known limitations
No public artifacts; no independent rerun; unresolved governance decisions.

## 11. Reproducibility instructions
Not included.

## 12. Current research status
**Abandoned/blocked pending decisions and validation.**
