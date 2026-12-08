# Dataset & Privacy Policy

## Prohibited materials (must not be in this release)

- Medical images (e.g., NIfTI), segmentation masks, or derived pixel-level arrays.
- Patient identifiers, patient mappings, split files containing identifiers.
- Per-patient/per-lesion predictions or metrics derived from restricted datasets.
- Model checkpoints/weights trained on restricted data.
- Raw logs/configs/artifacts exposing restricted paths or credentials.
- Sealed held-out test data.

## BrainMetShare

BrainMetShare is referenced only as dataset context in policy/status documents. This release does **not** redistribute BrainMetShare data or derived patient-level artifacts.

No BrainMetShare-derived aggregate metrics/plots/confidence intervals/statistical summaries are included because redistribution permission is unresolved.

## Handling rule

If an artifact's provenance or permission is unclear, it is excluded from the public tree and recorded as HOLD/EXCLUDE in documentation (not silently published).
