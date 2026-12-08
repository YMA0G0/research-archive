# Archive Scope

## Scope statement

This candidate is a **curated, sanitized subset** of a private research workspace. It includes only artifacts that are (a) directly relevant to the documented research lines, (b) safe to inspect without restricted data, and (c) not blocked by unresolved redistribution permission.

The original source (local path redacted; commit `1a38d32f6d6718f803fcd1aa985377560188e731`) was treated as read-only. The previous staging release was not modified.

## Included (public release tree)

| Path | Classification | Rationale |
|---|---|---|
| `research/src/pdo_lesion/**` | INCLUDE | Self-contained synthetic PDO-lesion source package copied from source commit; no dataset dependency observed. |
| `research/tests/pdo_lesion/**` | INCLUDE | Synthetic/unit test suite for PDO-lesion package. |
| `research/configs/{quick.yaml,synthetic.yaml}` | INCLUDE | Synthetic PDO-lesion configs; no restricted data paths. |
| `research/skiplab/{losses.py,model.py,stats_exact.py,README.md}` | INCLUDE | Generic research utilities; reviewed for restricted-data coupling. |
| `research/tools/{procutil.py,source_manifest.py,README.md}` | INCLUDE | Generic utility scripts; reviewed. |
| `research/PDOV3/{README.md,README_PROMPT_PACK.md,pyproject.toml,docs/*.md}` | INCLUDE | Documentary PDOV3 materials; local-path references sanitized. |
| `research/synthetic_exp_lessio/{README.md,config.json}` | INCLUDE | Archived exploratory LessIO documentation/config with redacted historical path/ID strings. |
| Root `*.md`, `CITATION.cff`, manifests, validator script | INCLUDE | Required release documentation and integrity controls. |

## Excluded / held (not in public release)

| Artifact class | Status | Reason |
|---|---|---|
| BrainMetShare images/masks/NIfTI/patient IDs/split files/predictions | EXCLUDE | Restricted dataset/patient-derived material; not redistributable. |
| Model checkpoints/weights (`*.pt`, `*.pth`, `*.ckpt`) and run outputs/logs | EXCLUDE | Restricted-data provenance and/or unresolved redistribution permission; also risk of embedded paths/metadata. |
| Sealed held-out test data (`experiments/m0_pdo_full_20epochs/heldout_test_data/test/images.npz`) | EXCLUDE | Explicitly sealed; never accessed. |
| `research/PDOV3/reconstruct_disassembly.py` and `reconstruct_engine.py` | EXCLUDE | Pyc/disassembly utilities with internal hardcoded paths; no reproducibility value for released source. |
| `research/tools/feasibility_tversky.py` | EXCLUDE | Depends on excluded BrainMetShare/run artifacts and embedded source-run paths; not safely releasable. |
| `research/tools/audit_normalization.py` | EXCLUDE/HOLD | Utility references restricted dataset workflow; not included in this public tree. |
| WSG/X1/SPRH/Hyper-Head/Microlocal run artifacts and source experiment outputs | HOLD/EXCLUDE | Mixed restricted-data provenance, incomplete verification, and redistribution uncertainty. |
| Aggregate BrainMetShare-derived metrics/plots/CIs/summaries | HOLD | Redistribution permission unresolved (Stanford AIMI). |

## Boundary rules

- No file in this tree may contain patient identifiers, medical images/masks, secrets, or original local usernames/paths.
- No claim in this tree may exceed available evidence.
- Unresolved legal permission => exclude material, keep question documented.
