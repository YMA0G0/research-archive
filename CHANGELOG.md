# Changelog

## Unreleased

- docs(research-closure): add evidence-calibrated closure reports for every research line in `synthetic_exp_clean`, with `reports/closure/INDEX.md`, per-line `reports/closure/<line-slug>.md`, `RESEARCH_STATUS.md` rows, `MANIFEST.csv` additions, and one changelog entry. Conservative statuses (`DISCOVERY | NEGATIVE | INCONCLUSIVE | NO-GO`); repo vocabulary `Implemented` / `Executed` / `Validated`; restricted-data lines report method + status + results withheld; no restricted metrics, images, masks, patient identifiers, checkpoints, run outputs, or dataset-derived plots are copied. No new experiments were run.

## v0.2.0 — 2026-12-08 (curated research archive update)

### Added
- Complete PDO-lesion synthetic research package (`research/src/pdo_lesion/`), including models/ops/utils/eval/viz/analysis modules, synthetic configs, and pytest suite.
- Evidence-calibrated research documentation: `RESEARCH_STATUS.md`, `METHODOLOGY.md`, `SCIENTIFIC_LIMITATIONS.md`, `REDISTRIBUTION_STATUS.md`, `DATASET_POLICY.md`, per-line `reports/`.
- Release-integrity controls: `MANIFEST.csv`, `PUBLIC_RELEASE_MANIFEST.csv` (SHA-256), `MANIFEST_SCHEMA.md`, and `scripts/validate_release.py`.
- Restored public data-ethics/provenance docs: `docs/DATA_AND_ETHICS.md`, `docs/INTELLECTUAL_LINEAGE.md`.

### Changed
- README and archive scope rewritten to clarify this is a curated research archive, not a complete portfolio and not a clinical-validated release.
- PDO mathematical description corrected to match implementation order (Fourier filtering, inverse FFT, spatial gain modulation, then wavelet/aggregation/readout).
- Reproducibility and publication reports updated with measured validation results.
- Citation metadata updated for v0.2.0.

### Removed
- `research/PDOV3/reconstruct_disassembly.py` and `research/PDOV3/reconstruct_engine.py` (non-reproducible internal-path stubs).
- `research/tools/feasibility_tversky.py` (local-path and restricted-run workflow coupling).

### Security / rights boundary
- No BrainMetShare patient images/masks/identifiers/splits, no dataset-derived predictions/metrics/plots/checkpoints/logs, and no sealed test data added.
- BrainMetShare/Stanford AIMI redistribution permission remains unresolved for dataset-derived materials.
- No open-source license is granted by this release.

## v0.1.0 — 2026-12-08

- Initial curated public research archive snapshot.
