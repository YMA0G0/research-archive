# Data and Ethics

## Dataset Boundary

This archive explicitly **does not distribute** any BrainMetShare-derived materials.
The following categories are excluded:

### Excluded: BrainMetShare Medical Images and Labels
- NIfTI, DICOM, MRI, CT, or other medical images
- Segmentation masks and labels
- Image slices, crops, overlays, and screenshots
- Dataset archives or download contents

### Excluded: Patient Identifiers and Mappings
- All patient identifiers (Mets_001 through Mets_105)
- Patient-level records and subject-level data
- Patient mapping tables or split specifications

### Excluded: Restricted Trained Artifacts
- Model checkpoints (.pt, .pth, .ckpt) trained on BrainMetShare
- Patient-specific prediction maps
- Model outputs tied to restricted patients

### Excluded: Permission-Dependent Results
- Aggregated BrainMetShare metrics currently marked REVIEW:
  - test_results.json
  - validation_results.json
  - checkpoint_comparison.json
- These require Stanford written clarification (Author Decision G) before any
  redistribution claim can be made.

## Path Sanitization

Where configuration files or code referenced restricted paths, sanitization
has been applied:

| Original Path | Sanitized Replacement |
|---|---|
| `/data/datasets/brainmetshare_nifti/train` | `<DATASET_ROOT>` (documented as external; not included) |
| `/home/grothyous/...` | `/home/USER/...` |

Replacing a restricted dataset path with `<DATASET_ROOT>` does NOT automatically
make a script safe to publish. Each script was inspected to verify that it does
not read, compute, or output patient-specific results or restricted data.

## Third-Party Copyright and Attribution

- **Bibliographic references and independently written summaries** may be retained
  with proper citations.
- **Do not redistribute complete academic papers or books.**
- **Do not include the existing PDF unless its redistribution license is explicitly
  verified.**
- **Existing copyright notices and attribution must be preserved** in all third-party
  materials included in the archive.
- **Never reproduce substantial copyrighted text.**

## No Open-Source License Grant

This repository is publicly accessible, but **public availability must not be
interpreted as public-domain status or automatic permission to reuse the material.**

No explicit open-source license (MIT, Apache, GPL, BSD, or another) has been
granted or applied. See `LICENSE_STATUS.md` for the full statement.

Third-party components retain their applicable licenses. Public visibility does
not grant implied permission to reuse, redistribute, or modify the material.

## No Institutional Affiliation

This archive is maintained by Youssef Magdy (GitHub: @YMA0G0). It is not
affiliated with any institution, university, or organization. The original source
project is at `/data/projects/proj26/skip_diag_pilot/` (commit
`1a38d32f6d6718f803fcd1aa985377560188e731`, branch `main`).

The nine existing private GitHub repositories remain private and unchanged.

## Data Availability Statement

- **BrainMetShare dataset**: Not distributed. External dataset at
  `/data/datasets/brainmetshare_nifti/train` with 105 patients, 15,750 slices,
  256×256. Redistribution rights not available; Stanford's retained rights apply
  regardless of third-party uploads (e.g., Kaggle).

- **Synthetic data used in this archive**: All synthetic data generation uses
  independently controlled random seeds and does not reference restricted
  datasets. After path sanitization, no configuration files or code contain
  actual patient-identifiable paths.

- **Reproducible outputs**: All included code produces verifiable outputs with
  synthetic or generic data. No restricted data is required for reproduction.

## Ethics and Privacy Summary

- **Patient privacy**: All patient identifiers (Mets_001–Mets_105) are excluded.
  No patient mapping tables or subject-level records are included.

- **Data rights**: BrainMetShare redistribution rights are not available. The
  archive only includes independently authored, synthetic, or sanitized materials.

- **No implied license**: Public visibility does not grant an open-source license,
  public-domain status, or automatic permission to reuse, modify, or redistribute
  the material.

- **Third-party attribution**: All copyright notices and attribution in
  third-party materials are preserved. No substantial copyrighted text is
  reproduced.