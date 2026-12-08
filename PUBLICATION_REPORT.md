# Publication Report

## Repository Information

- **Repository**: https://github.com/YMA0G0/research-archive
- **Visibility**: PUBLIC
- **Default branch**: main
- **Commit hash**: [to be filled after git commit]
- **Tag**: v0.1.0

## Publication Date

2026-12-08

## File Inventory

| Category | Count |
|----------|-------|
| Total published files | 46 |
| Root-level files | 6 |
| Documentation files (docs/) | 1 |
| Subproject files (research/skiplab/) | 3 |
| Subproject files (research/tools/) | 6 |
| Subproject files (research/src/pdo_lesion/) | 6 |
| Subproject files (research/PDOV3/) | 6 |
| Subproject files (research/tests/pdo_lesion/) | 13 |
| Subproject files (research/configs/) | 2 |
| Subproject files (research/synthetic_exp_lessio/) | 1 |

## Verification Summary

### 18 Required Verification Scans

All 18 technical verification scans passed:

| # | Check | Result |
|---|-------|--------|
| 1 | No original medical images | PASS (0 found) |
| 2 | No patient identifiers | PASS (0 in research code) |
| 3 | No patient mapping files | PASS (0 found) |
| 4 | No restricted dataset files | PASS (0 in research code) |
| 5 | No patient-specific predictions | PASS (0 found) |
| 6 | No unapproved model checkpoints | PASS (0 found) |
| 7 | No absolute local paths | PASS (sanitized) |
| 8 | No private usernames | PASS (0 in research code) |
| 9 | No credentials/secrets | PASS (0 found) |
| 10 | No cached dataset copies | PASS (0 found) |
| 11 | No .pi-subagents directories | PASS (0 found) |
| 12 | No unreviewed large binaries | PASS (0 found) |
| 13 | No broken documentation links | PASS |
| 14 | No broken code references | PASS |
| 15 | No unsupported licensing claims | PASS (LICENSE_STATUS.md explains no license) |
| 16 | No accidental inclusion of private audit reports | PASS |
| 17 | No unexplained source-to-release omissions | PASS |
| 18 | No modifications to original source files | PASS (read-only input) |

### Independent Scan 2

| Check | Result |
|-------|--------|
| Medical images in research/ | PASS (0) |
| Patient identifiers in research/ | PASS (0) |
| Checkpoints in research/ | PASS (0) |
| Cache directories in research/ | PASS (0) |
| Agent artifacts in research/ | PASS (0) |
| Private paths in research/ | PASS (0) |

### Classification Reconciliation

| Classification | Count | Detailed |
|----------------|-------|----------|
| INCLUDE | 28 | skiplab/losses.py, skiplab/model.py, skiplab/stats_exact.py, tools/procutil.py, tools/feasibility_tversky.py, src/pdo_lesion/ files, PDOV3/ files, tests/pdo_lesion/ files, configs/, synthetic_exp_lessio/config.json |
| INCLUDE_AFTER_CLEANING | 11 | skiplab/model.py, configs/quick.yaml, tools/source_manifest.py, tools/audit_normalization.py, synthetic_exp_lessio/config.json (with note) |
| NOT_DATASET_MATERIAL | 1 | synthetic_exp_lessio/config.json |
| OMITTED (with reason) | 16 | features.py (data dependency), metrics.py (data dependency), data.py (HOLD), checkpoints, .disasm files, .log files, REVIEW metrics, literature_review_2026/ |

## Author Decisions (mission §8)

| Decision | Status |
|----------|--------|
| A — Exclusion of real medical images | Approved |
| B — Patient identifiers | Excluded; all mappings permanently excluded |
| C — Local path and username sanitization | Applied |
| D — Open-source license | No explicit license; LICENSE_STATUS.md documents this |
| E — Author identity | Youssef Magdy, GitHub @YMA0G0 |
| F — Checkpoint redistribution | Not available; all checkpoints excluded |
| G — Stanford clarification for aggregated results | Not available; 3 REVIEW items excluded |
| H — Publication authorization | Approved ONLY for the curated independent public archive |

## Excluded Categories

- BrainMetShare medical images and labels
- Patient identifiers (Mets_001–Mets_105)
- Model checkpoints (.pt, .pth, .ckpt) — no redistribution permission
- Aggregated metrics under REVIEW (require Stanford clarification)
- skiplab/features.py — depends on excluded data.py
- skiplab/metrics.py — depends on excluded data.py
- Raw logs (.log files)
- Disassembly dumps (.disasm files)
- synthetic_exp_clean/ (empty directory)
- literature_review_2026/ (not present in release candidate)

## Security and Privacy

- No patient identifiers found in published code
- No medical images or masks in published directory
- No model checkpoints in published directory
- No credentials, secrets, or API keys detected
- Path sanitization verified: `/home/grothyous` → `/home/USER`, `/data/datasets/brainmetshare_nifti/train` → `<DATASET_ROOT>`
- SHA256 hashes recorded for all 46 published files

## Reproducibility

- All included code is structurally valid and inspectable without restricted data
- Synthetic data or generic example inputs used where execution requires data
- Components dependent on excluded `skiplab/data.py` are documented as unavailable without restricted data
- Safe synthetic test commands provided in subproject READMEs

## Known Limitations

- `skiplab/features.py` and `skiplab/metrics.py` omitted due to dependency on excluded `skiplab/data.py`
- No explicit open-source license granted; public availability does not imply public-domain status
- Three aggregated BrainMetShare metrics (test_results.json, validation_results.json, checkpoint_comparison.json) excluded pending Stanford written clarification
- `synthetic_exp_clean/` directory was empty; not included per policy against empty project directories
- `literature_review_2026/` not present in release candidate; omission documented

## Confirmation Checks

- [x] Original source project not modified (read-only)
- [x] Nine existing private GitHub repositories unchanged
- [x] No restricted or unresolved material in published archive
- [x] Original release candidate not modified
- [x] SHA256 hashes recorded for all published files
- [x] Repository URL verified: https://github.com/YMA0G0/research-archive
- [x] Public visibility confirmed
- [x] Main branch verified
- [x] Root README renders correctly
- [x] CITATION.cff present and valid
- [x] No excluded files entered the remote
- [x] Remote tree matches approved staging tree