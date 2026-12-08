# Archive Scope

## Included Independent Research Contributions

This archive contains a curated independent subset of research contributions,
excluding all BrainMetShare-derived materials, patient-specific outputs,
and permission-dependent artifacts.

### INCLUDED

| Subproject | Classification | Rationale |
|------------|---------------|-----------|
| `skiplab/losses.py` | INCLUDE | Generic loss function implementations; no dataset dependency |
| `skiplab/model.py` | INCLUDE_AFTER_CLEANING | U-Net architecture; generic; path review completed |
| `skiplab/stats_exact.py` | INCLUDE | Generic statistical methods; no dataset dependency |
| `tools/procutil.py` | INCLUDE | Process safety utilities; generic |
| `tools/feasibility_tversky.py` | INCLUDE | Optimization feasibility checks; generic |
| `src/pdo_lesion/` | INCLUDE | Independent PDO synthetic framework; separate codebase |
| `PDOV3/` | INCLUDE | Independent PDO reconstruction engine |
| `tests/pdo_lesion/` | INCLUDE | Test code for pdo_lesion; separate codebase |
| `configs/synthetic.yaml` | INCLUDE | PDO synthetic benchmark config; no BrainMetShare dependency |
| `configs/quick.yaml` | INCLUDE_AFTER_CLEANING | SMAKE data config; reviewed for restricted paths |
| `research/tools/source_manifest.py` | INCLUDE_AFTER_CLEANING | Source-only change gate; generic |
| `research/tools/audit_normalization.py` | INCLUDE_AFTER_CLEANING | Generic per-slice image variance audit; algorithm is generic; running requires restricted data |
| `research/synthetic_exp_lessio/config.json` | NOT_DATASET_MATERIAL | LessIO legacy line; v1 on BrainMetShare but v2 explicitly NO-GO; paths sanitized |
| `research/PDOV3/` | INCLUDE | Independent reconstruction engine; separate from restricted data |
| `research/src/pdo_lesion/` | INCLUDE | Independent PDO framework; separate codebase |
| `research/tests/pdo_lesion/` | INCLUDE | Test code; separate codebase |

### OMITTED (with reason)

| File or Directory | Classification | Reason |
|-------------------|---------------|--------|
| `skiplab/features.py` | OMIT | Imports `LesionSliceDataset` from excluded `skiplab/data.py` (HOLD) |
| `skiplab/metrics.py` | OMIT | Imports `connected_components` from excluded `skiplab/data.py` (HOLD) |
| `skiplab/data.py` | HOLD | Data-loading logic tightly coupled to BrainMetShare format |
| `synthetic_exp_clean/` | OMIT | Empty directory; per policy, empty project directories are not created in the public archive |
| `literature_review_2026/` | OMIT | Not present in the release candidate; omission documented |
| All `.pt`/`.pth`/`.ckpt` checkpoints | HOLD_FOR_PERMISSION | No written redistribution permission available |
| All `.disasm` files (PDOV3/disassembly/) | EXCLUDE | Disassembly dumps per archive security policy |
| All `.log` files (raw logs) | EXCLUDE | Raw logs per archive security policy |
| Aggregated REVIEW metrics (test_results.json, validation_results.json, checkpoint_comparison.json) | REVIEW | Require Stanford written clarification (Author Decision G) |

## Exclusion Rationale

- **BrainMetShare-derived materials**: All patient data, medical images, model checkpoints trained on BrainMetShare, and patient-specific outputs are excluded. The original dataset (`/data/datasets/brainmetshare_nifti/train`) is external and not redistributable.

- **Patient identifiers**: All patient identifiers (Mets_001–Mets_105) are excluded. No patient identifier mapping or migration table is included.

- **Path sanitization**: `/home/grothyous` has been replaced with `/home/USER` and `/data/datasets/brainmetshare_nifti/train` has been replaced with `<DATASET_ROOT>` where encountered in code configuration files.

- **Permission-dependent artifacts**: Model checkpoints and three aggregated metrics (test_results.json, validation_results.json, checkpoint_comparison.json) require written redistribution permission from Stanford and are excluded until permission is obtained.

- **Dependency closure**: `skiplab/features.py` and `skiplab/metrics.py` are omitted in their current form because they import from `skiplab/data.py`, which is classified HOLD. A clean room redesign of the data interface would be required for inclusion.

## Relationship to Original Source

This archive is a curated independent subset. The original source project at
`/data/projects/proj26/skip_diag_pilot/` is read-only and must not be modified.
The release candidate at
`/data/projects/proj26/skip_diag_pilot_clean_v3/skip_diag_research_archive/`
served as the starting point; the public archive was built from the release candidate,
not by modifying the original source.

## Verification

All included files have been verified to not contain patient identifiers, medical
images, or model checkpoints trained on restricted data. SHA256 hashes are
recorded in the public release manifest (PUBLIC_RELEASE_MANIFEST.csv).

Uncluded files and their dispositions are documented above. The audit reports
(`reports/01_*.md` through `reports/08_*.md`) and manifests (`manifests/*.json`)
from the V3 audit process provide the evidentiary basis for classification decisions.