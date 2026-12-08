# Changelog

## v0.1.0 — Initial Curated Research Archive

### Added

- Initial release of the curated independent research archive
- Core mathematical and statistical utilities (`skiplab/losses.py`, `skiplab/stats_exact.py`)
- U-Net architecture model (`skiplab/model.py`)
- Process safety and feasibility tools (`tools/procutil.py`, `tools/feasibility_tversky.py`)
- PDO lesion framework (`src/pdo_lesion/`)
- PDOV3 reconstruction engine (`PDOV3/`)
- PDO synthetic benchmark configurations (`configs/synthetic.yaml`, `configs/quick.yaml`)
- PDO test suite (`tests/pdo_lesion/`)
- Source manifest and audit normalization utilities (`tools/source_manifest.py`, `tools/audit_normalization.py`)
- Synthetic experiment configuration (`synthetic_exp_lessio/config.json`) with NOT_DATASET_MATERIAL designation
- Research map and intellectual lineage documentation

### Emitted (omitted with reason)

- `skiplab/features.py` — omitted; data interface tightly coupled to excluded `skiplab/data.py` (HOLD)
- `skiplab/metrics.py` — omitted; data interface tightly coupled to excluded `skiplab/data.py` (HOLD)
- `skiplab/data.py` — HOLD; data-loading logic tightly coupled to BrainMetShare format
- `synthetic_exp_clean/` — empty directory; not included per policy
- All model checkpoints (.pt, .pth, .ckpt) — HOLD_FOR_PERMISSION; written redistribution permission required
- All `.disasm` files (PDOV3/disassembly/) — disassembly dumps; excluded per archive security policy
- All raw `.log` files — excluded per archive security policy
- Aggregated BrainMetShare metrics under REVIEW — require Stanford written clarification
- `literature_review_2026/` — not present in release candidate; omission documented

### Changed

- Path sanitization: `/home/grothyous` → `/home/USER` and `/data/datasets/brainmetshare_nifti/train` → `<DATASET_ROOT>` in applicable configuration files

### Deprecated

- None in this initial release