# Release Audit Report (v2 Fresh Self-Audit)

**Audit date:** 2026-12-08  
**Audited release:** `<release-root>/`  
**Source (read-only):** local source workspace at redacted path, commit `1a38d32f6d6718f803fcd1aa985377560188e731` (dirty worktree recorded in preservation metadata outside this release).  
**Prior staging (not modified):** `<staging-root>/` existing candidate preserved by backup tarball + SHA256 outside this release.

## 1. Safety / preservation checks

| Check | Result | Evidence |
|---|---|---|
| Source modified | NO | No writes performed to source; only read/inspection commands and pytest execution in source earlier for evidence. |
| Prior staging modified | NO | New directory created; no edits to existing staging files. |
| New release created | YES | `2026-12-08_publication_ready_v2` created. |
| Existing staging backup | YES | Backup tarball + SHA256 stored outside release (`<external-preservation-path>/`). |
| Sealed held-out data accessed | NO | No commands referenced `heldout_test_data/test/images.npz`. |
| Training/expensive experiments run | NO | Only py_compile, pytest, manifest/validation scripts, and file inspections. |

## 2. Manifest / filesystem integrity

| Check | Result | Evidence |
|---|---|---|
| Manifest rebuilt from filesystem | PASS | `MANIFEST.csv` and `PUBLIC_RELEASE_MANIFEST.csv` generated from actual tree. |
| Schema/columns valid | PASS | Validator checks exact header/column count. |
| Duplicate paths | PASS (0) | Validator. |
| Missing files / unexpected files | PASS (0 / 0) after regeneration | Validator. |
| SHA256 present and verified | PASS (all rows) | Validator recomputes hashes. |
| Public manifest == authoritative manifest | PASS | Validator byte-identity check. |
| HOLD/REVIEW/EXCLUDE rows in public manifest | PASS (none) | Manifest contains only INCLUDE. |

## 3. Content/security scan

| Scan | Result | Evidence |
|---|---|---|
| Original local username/path literals (`/<REDACTED_LOCAL_USER_PATH>`, source repo absolute path) | PASS (none found) | `grep` scan + validator sensitive-pattern scan. |
| Patient ID pattern `Mets_###` | PASS (none found) | `grep` + validator. |
| BrainMetShare NIfTI path literal | PASS (none found) | `grep` + validator. |
| Private key / token patterns | PASS (none found) | Validator patterns. |
| Medical images/masks/checkpoints in tree | PASS (none found by extension/name scan) | No `.nii/.nii.gz/.pt/.pth/.ckpt/.npz/.npy` in release tree. |
| Symlink escape | PASS (no symlinks) | Validator checks symlinks. |

## 4. Scientific claim calibration

| Area | Result | Notes |
|---|---|---|
| PDO-lesion | CALIBRATED | 94/94 pytest pass recorded; claims limited to software-tested synthetic behavior. |
| WSG | CALIBRATED | Prior "no experiments executed" corrected to "execution evidence present in source; not validated/not publicly released". |
| X1 | CALIBRATED | Stage A completion and Stage B smoke failure evidenced; x1c-x1e directories empty of files in inspected snapshot. |
| SPRH | CALIBRATED | Prereg/decision counts and code-level mechanism concerns documented; historical outcomes not rerun. |
| Hyper-Head | CALIBRATED | Code-level threshold/bootstrap defects evidenced; historical CI values not re-derived. |
| LessIO | CALIBRATED | NO-GO + synthetic artifact existence documented; no validated BrainMetShare experimental claim. |
| Microlocal/Literature | EXCLUDED | Not curated/permission-cleared for public candidate. |

## 5. Reproducibility checks executed

| Check | Command | Result |
|---|---|---|
| Python compile | `python -m py_compile $(find research -name '*.py' -print)` | PASS |
| PDO tests | `PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion` | PASS (`94 passed, 7 warnings in 7.13s`) |
| Release validator | `python scripts/validate_release.py --root .` | PASS (final run recorded in PUBLICATION_REPORT.md) |

## 6. Known residual risks / blockers

1. **Legal/permission unresolved:** Stanford AIMI/BrainMetShare redistribution permission not obtained for dataset-derived materials (all excluded). This blocks public-release/legal-clearance claims.
2. **Historical evidence not fully reproducible from public package:** WSG/X1/SPRH/Hyper-Head/Microlocal/LessIO run artifacts are excluded; status is evidence-calibrated but not fully revalidated.
3. **PDOV3 is documentary only:** no runnable validated reconstruction pipeline included.
4. **Test warnings:** 7 non-failing warnings observed in pytest run.

## 7. Verdict

**READY FOR RESEARCHER REVIEW ONLY**.

The package is internally consistent and safer than the prior staging candidate, but unresolved external permissions and incomplete independent revalidation prevent a public-release claim.
