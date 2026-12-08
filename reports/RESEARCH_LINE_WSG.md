# Research Line: WSG (Clean-Line / WSG Experiments)

## 1. Research question
Can wavelet/scattering-gain style architectures (WSG variants) provide useful lesion-related behavior under the project's evaluation protocol?

## 2. Original hypothesis
Project materials explored WSG model variants as an alternative/experimental line; prior closure language overclaimed "no experiments executed".

## 3. Mathematical / computational formulation
Not re-derived in this release. Source code/configs exist under `synthetic_exp_clean/wsg/` (source workspace, not included).

## 4. Architecture / algorithm
Source indicates WSG model variants (e.g., B4) with UNet/scattering-related configuration fields (see source `final_summary.json`/`metadata.json` for runs inspected).

## 5. Experimental design
Source contains run scripts/configs and output trees; this release does not package them.

## 6. Data provenance
Inspected source run metadata references dataset split hashes/patient counts and local execution environment; redistribution permission for dataset-derived artifacts is unresolved. No WSG run artifacts are included in v2.

## 7. Actual execution status (evidence observed in source)
- **Executed evidence present:** `synthetic_exp_clean/wsg/outputs/B4_COLDSTART_E0_TO_E90_SEED20261127/` and `.../B4_WARMSTART_E20_TO_E90_SEED20261127_RETRY01/` contain configs, metadata, logs, history, checkpoints, summaries.
- **Example observed:** B4 warmstart retry `final_summary.json` records completed epochs 90, runtime 2547.8s, seed 20261127, val_dice mean 0.4264 (n=70), etc.
- **Not established:** independent scientific validity, comparable baselines, or publishable claim.

## 8. Results
Raw run summaries exist in source but are not permission-cleared for release and were not independently reproduced. No performance claim is published in this candidate.

## 9. Negative / inconclusive findings
Previous "no experiments executed" statement is contradicted by execution artifacts. Scientific conclusion remains unresolved for public release.

## 10. Known limitations
- Restricted-data provenance risk.
- No independent rerun.
- No held-out/public evaluation package.

## 11. Reproducibility instructions
Not reproducible from this public candidate (artifacts/data excluded). Source-only investigation required under authorized access.

## 12. Current research status
**Implemented code + execution evidence present in source; scientific outcome not validated and not publicly released.**
