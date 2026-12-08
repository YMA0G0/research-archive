# Manifest Schema

This schema defines the authoritative release manifest for this archive.

## Files

- `MANIFEST.csv` — authoritative manifest for every file in the public release tree (excluding `.git/` internal objects; repository metadata files are listed as files when present).
- `PUBLIC_RELEASE_MANIFEST.csv` — identical to `MANIFEST.csv` for this release (single public tree).

## Required columns (exact order)

| Column | Description |
|---|---|
| `path` | POSIX relative path from release root. No leading `./`. |
| `file_type` | `markdown`, `python`, `yaml`, `json`, `toml`, `csv`, `cff`, `text`, `other` (controlled). |
| `research_line` | Controlled value: `pdo_lesion`, `skiplab`, `pdov3`, `synthetic_exp_lessio`, `tools`, `tests`, `docs`, `release_metadata`. |
| `classification` | Controlled value: `INCLUDE`, `EXCLUDE`, `HOLD`, `REVIEW`. Public release tree must contain only `INCLUDE`. |
| `description` | One-line factual description of file purpose/content. |
| `provenance` | Source provenance (e.g., copied from source path at commit, or authored in release). |
| `sha256` | Lowercase hex SHA-256 of file bytes. Required for every `INCLUDE` record. |
| `license_status` | `repository_default_all_rights_reserved`, `third_party_license_verified`, `unknown`, or specific SPDX/license note. |
| `redistribution_status` | `author_authored_release_included`, `third_party_verified`, `restricted_excluded`, `permission_unresolved_excluded`, `not_applicable`. |
| `review_notes` | Short audit note; empty allowed only when no note needed. |

## Controlled classification rules

- `INCLUDE`: file is present in public release after review/sanitization and has verified SHA-256.
- `EXCLUDE`: not in public release; may be listed only in internal ledgers/reports, not in public manifest.
- `HOLD`: requires external decision/permission; must not be present in public release.
- `REVIEW`: requires review; must not be present in public release.

The public release manifests contain only `INCLUDE` rows.

## Validation invariants

1. CSV parses with the exact header and same column count per row.
2. No duplicate `path` values.
3. Every `path` exists in release tree.
4. Every file in release tree (except `.git/`) is represented exactly once.
5. No path escapes release root (`..`, absolute path, symlink escape).
6. `classification` values are only allowed values.
7. Every `INCLUDE` row has a 64-char lowercase SHA-256 matching file bytes.
8. No `HOLD`/`REVIEW`/`EXCLUDE` rows in public manifest.
9. No Markdown/prose outside CSV fields.

## Hash command

```bash
python scripts/validate_release.py --root .
```
