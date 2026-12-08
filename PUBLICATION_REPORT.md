# Publication Report (v2)

**Release candidate:** `<release-root>/`  
**Date:** 2026-12-08  
**Source (read-only):** redacted local path, commit `1a38d32f6d6718f803fcd1aa985377560188e731` (dirty worktree recorded outside release).  
**Previous staging:** preserved, not modified.

## Measured validation values

| Metric | Value |
|---|---:|
| Files in release tree (total) | 84 |
| Manifest rows (`MANIFEST.csv`) | 82 |
| Unique manifest paths | 82 |
| Manifest self-files excluded from rows (`MANIFEST.csv`, `PUBLIC_RELEASE_MANIFEST.csv`) | 2 |
| SHA256 verified rows | 82/82 |
| SHA256 mismatches | 0 |
| Duplicate manifest paths | 0 |
| Missing manifest files | 0 |
| Unexpected non-manifest files | 0 |
| Files by research line (manifest) | release_metadata: 17, reports: 9, pdov3: 10, pdo_lesion: 25, skiplab: 4, synthetic_exp_lessio: 2, tests: 11, tools: 3, scripts: 1 |
| Files by type (manifest) | markdown: 36, python: 40, yaml: 2, json: 1, toml: 1, csv: 1, cff: 1 |
| Research source files under `research/` (manifest) | 55 |

## Tests / checks

| Check | Result | Notes |
|---|---|---|
| `python -m py_compile $(find research -name '*.py' -print)` | PASS | Exit 0. |
| `PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion` | PASS | `94 passed, 7 warnings in 7.13s` (Python 3.14.10, pytest 9.1.1, numpy 2.4.6, torch 2.14.0+cu130). |
| `python scripts/validate_release.py --root .` | PASS | Final validator run: `ok=true`, `errors=0`, `warnings=0`, `manifest_rows=82`, `actual_files=84`. |
| Training runs | NOT RUN | Prohibited by mission. |
| BrainMetShare experiments | NOT RUN | Restricted dataset / unresolved permission. |
| Sealed held-out evaluation | NOT RUN | Prohibited. |
| WSG/X1/SPRH/Hyper-Head/Microlocal reruns | NOT RUN | Not included; restricted/provenance/compute constraints. |
| PDOV3 execution | NOT RUN | No runnable validated pipeline in this package. |

## Security / boundary results

| Check | Result |
|---|---|
| Medical images/masks/checkpoints in tree | NONE FOUND by extension/name scan |
| Original local username/path literals in release | NONE FOUND by grep/validator |
| `Mets_###` patient-ID pattern in release | NONE FOUND |
| Private-key/token pattern scan | NONE FOUND |
| Symlinks escaping root | NONE FOUND |
| BrainMetShare-derived artifacts included | NO (excluded/held) |

## Inclusion/exclusion/hold summary

| Category | Count | Notes |
|---|---:|---|
| Included files (manifest rows) | 82 | Public release tree. |
| Held items (documented, not in tree) | 4 classes | BrainMetShare-derived aggregates/checkpoints/run artifacts; restricted workflow scripts; unresolved-permission materials (see `REDISTRIBUTION_STATUS.md`). |
| Excluded item classes | 8+ classes | Patient data/images/masks/IDs, checkpoints, raw run logs/outputs, sealed held-out data, decompiler/disassembly scripts, restricted-data utility scripts, uncurated line artifacts. |
| Files requiring external review before any public release | 0 in tree | Blockers are external permission/provenance decisions; restricted items remain outside tree. |

## Final verdict

**READY FOR RESEARCHER REVIEW ONLY**

### Why not public release
- Stanford AIMI/BrainMetShare redistribution permission remains unresolved for dataset-derived materials (none included).
- Historical line claims (WSG/X1/SPRH/Hyper-Head/Microlocal/LessIO) are only partially verifiable from public-safe artifacts and were not fully rerun.
- PDOV3 is documentary only.

### What is defensible now
- The v2 tree is manifest-consistent, hash-verified, and free of detected restricted/local-secret patterns.
- PDO-lesion synthetic tests pass in-recorded environment.
- Exclusions and unresolved blockers are explicit.
