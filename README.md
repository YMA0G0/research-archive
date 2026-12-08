# Research Archive (Curated v0.2.0 Candidate)

**Author:** Youssef Magdy (`@YMA0G0`)  
**Repository:** https://github.com/YMA0G0/research-archive

This repository is a curated research archive, not a complete representation of the author's entire research portfolio.

It is an evidence-calibrated public snapshot derived from a private research workspace. It is **not** a claim of clinical validation, dataset redistributability, or complete experimental closure.

## What this archive contains

| Included line/artifact | What is included | Status |
|---|---|---|
| PDO-lesion synthetic pilot | Source code, synthetic configs, pytest suite, theory-check code | Implemented + software-tested (synthetic) |
| Skiplab utilities (subset) | `losses.py`, `model.py`, `stats_exact.py` | Implemented, limited validation |
| Tools (subset) | `procutil.py`, `source_manifest.py` | Implemented utility code |
| PDOV3 (documentary subset) | README/metadata/docs only | Historical/documentary; no executable reconstruction package claim |
| LessIO (archived exploratory) | Sanitized config + README/status note | Archived exploratory; NO-GO design decision documented |

## What this archive does NOT contain

- BrainMetShare images, masks, NIfTI files, patient identifiers, split manifests with identifiers, or patient-level predictions.
- Model checkpoints/weights, training caches, run outputs, logs, or dataset-derived metrics/plots/summaries derived from restricted data.
- Sealed held-out test data.
- Any material whose redistribution permission is unresolved.
- WSG/X1/SPRH/Hyper-Head/Microlocal run artifacts (kept out due to restriction/provenance/validation uncertainty).

## Executable vs documentary

| Component | Executable in this archive? | Evidence boundary |
|---|---|---|
| PDO-lesion synthetic package (`research/src/pdo_lesion`, `research/tests/pdo_lesion`, `research/configs`) | Yes (safe synthetic validation) | Software-tested synthetic behavior only; no clinical validation. |
| Skiplab utilities subset (`research/skiplab`) | Partially (importable utilities) | Limited verification; no end-to-end benchmark/restricted-data pipeline. |
| Tools subset (`research/tools`) | Partially (utility scripts) | Utility-level only. |
| PDOV3 (`research/PDOV3`) | Documentary only | No runnable validated reconstruction pipeline in this archive. |
| LessIO (`research/synthetic_exp_lessio`) | Documentary/config only | Archived exploratory; NO-GO documented. |

## Permission / reuse boundary

- No open-source license is granted. No permission is granted to reuse, redistribute, or create derivative works except as allowed by applicable law.
- BrainMetShare/Stanford AIMI redistribution permission is unresolved for dataset-derived materials; such materials are excluded.
- If rights/provenance are unclear, material is excluded rather than published.

## Safe validation (no training, no restricted data)

```bash
# from release root
python -m py_compile $(find research -name '*.py' -print)
PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion
python scripts/validate_release.py --root .
```

Recorded result for this candidate: `94 passed, 7 warnings in 7.13s` (Python 3.14.10, pytest 9.1.1, numpy 2.4.6, torch 2.14.0+cu130) on 2026-12-08. See `REPRODUCIBILITY.md`.

## Reading order

1. `ARCHIVE_SCOPE.md` — what is included/excluded and why.
2. `RESEARCH_STATUS.md` — calibrated status per research line.
3. `METHODOLOGY.md` — methods/architecture summaries.
4. `reports/RESEARCH_LINE_PDO_LESION.md` — strongest included technical line.
5. `SCIENTIFIC_LIMITATIONS.md` and `REDISTRIBUTION_STATUS.md` — hard boundaries.
6. `REPRODUCIBILITY.md` and `RELEASE_AUDIT_REPORT.md` — what was actually verified.
7. `docs/DATA_AND_ETHICS.md` and `docs/INTELLECTUAL_LINEAGE.md` — data/ethics and provenance context.

## Evidence boundary

- **Software tests passed** means the included pytest suite passed in the recorded environment.
- **Implemented** means code/docs exist.
- **Executed** means run artifacts/logs exist.
- **Validated** means evidence supports the stated claim within scope.
- None of the above implies clinical validity or permission to redistribute restricted dataset derivatives.

## License / permission

No open-source license is granted. See `LICENSE_STATUS.md` and `REDISTRIBUTION_STATUS.md`.
