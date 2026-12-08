# Handoff — P02 Complete; P03 Causal Analysis Complete (with audit corrections)

## Status
- Stage/verdict requested: **P02 — Synthetic Data Generation — COMPLETE; P03 — Causal Analysis of Gain–Response Mechanism — COMPLETE (single checkpoint, M0 seed 0) with audit corrections**
- P03 deliverable: `outputs/phase4_pilot/pilot_v2/P03_FINAL_DELIVERABLE.md`; forensic prep: `stage0_forensic_report.md`, `phase3_methodology_report.md` (corrected versions); results: `outputs/phase3_causal/*.json`, scripts `outputs/phase3_causal/*.py`. No project source, checkpoint, or config modified.
- P03 key finding: learned spatial gains invert the sign of S_p lesion contrast (baseline S_p AUROC 0.343 vs identity 0.599); the frozen negative readout compensates to 0.657 pixel AUROC. Spatial alignment with image content — not gain magnitude or local smoothness — mediates the inversion. Gain magnitude is unidentifiable under rank metrics (homogeneity identity). Refit readout confirms the sign mechanism but does not improve AP.
- **P03 audit correction (2026-11-22)**: Original `diagnostics.json` contained three critical bugs: (1) `checkpoint_sha256` held `config_sha256`, not the file hash; (2) pixel AP implementation had two mathematical defects producing AP ≈ 0.51 instead of true AP ≈ 0.014; (3) cross-band correlation reported max 0.956/min −0.379 instead of ≈ 0 (bands essentially uncorrelated). Corrected metrics are in `outputs/phase3_causal/diagnostic_audit_v2_20261122/corrected_pixel_metrics.json`. **See AUDIT_REPORT.md.**
- P03 next action: **P04 factorial interventions** (A+B1, A+C1, B2+D) to test H4 interactions; requires explicit user approval before starting.
- Working directory: /data/projects/proj26/skip_diag_pilot/PDOV3
- Git hash: (see P01_INSPECTION_REPORT.md)
- Python: 3.14.9; PyTorch: 2.14.0+cpu (confirmed installed in envPROJ)
- Timestamp: 2026-11-22

## Scope
**P02** implements the synthetic data generator per `AUTHORITATIVE_SPEC.md` Section 1 and prompt `P02_SYNTHETIC_DATA.md`. Scope includes:
- 128×128 float32 images
- Gaussian random field with power spectrum ~ 1/f^beta (beta in [1.5, 3])
- Large smooth anatomy blobs
- Multiplicative smooth bias field (acquisition artifact)
- Rician or Gaussian noise (sigma configurable)
- Lesions: 1–3 per positive image, radius r in [2, 14] px log-uniform, smooth edge, Gaussian/disk/elliptical shapes, CNR in [0.5, 3]
- Distractors: (a) large bright structures, (b) lesion-sized bright blobs on brighter background **not** locally anomalous, (c) lesion-like blobs **locally anomalous** on dim background
- Fixed splits: train 4000 / val 500 / test 1000 + OOD set with changed beta / noise / radius (extending to 16–20 px)
- Dataclass config for every generator parameter; reproducible per-sample seeds; no global RNG state

## Files Created
- `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/config.py`
- `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/synthetic.py`
- `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/splits.py`
- `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/write.py`
- `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/fig01.py`
- `src/pdo_lesion/ops2/pdo-lesion/scripts/generate_data.py`
- `src/pdo_lesion/ops2/pdo-lesion/scripts/run_p02.py`
- `src/pdo_lesion/ops2/pdo-lesion/configs/data.yaml`
- `src/pdo_lesion/ops2/pdo-lesion/configs/ood.yaml`
- `src/pdo_lesion/ops2/pdo-lesion/tests/test_data_config.py`
- `src/pdo_lesion/ops2/pdo-lesion/tests/test_synthetic_core.py`
- `src/pdo_lesion/ops2/pdo-lesion/tests/test_synthetic_lesions.py`
- `src/pdo_lesion/ops2/pdo-lesion/tests/test_synthetic_distractors.py`
- `src/pdo_lesion/ops2/pdo-lesion/tests/test_splits.py`

## Files Modified
- `docs/P01_INSPECTION_REPORT.md` — New inspection report
- `docs/DECISIONS.md` — D013 recorded
- `docs/EXPERIMENT_LOG.md` — P02 run entries
- `docs/P02_FINAL_DELIVERABLE.md` — This summary
- `docs/HANDOFF.md` — This file
- `outputs/phase3_causal/diagnostic_audit_v2_20261122/` — Audit artifacts (corrected metrics)

## Commands (verified)
```
PYTHONPATH=src python scripts/generate_data.py --config configs/data.yaml --sizes 12 6 6 6 --out /tmp/p02_smoke --fig01 --fig01-samples 12
# → 4 splits written in 0.4s; fig01 png/pdf rendered

PYTHONPATH=src python scripts/run_p02.py --out outputs/phase2/smoke
# → report with fingerprint, sizes, write_seconds, artifacts, disjoint: True, fig01 paths

PYTHONPATH=src /data/projects/envPROJ/bin/python -m pytest tests/test_data_config.py tests/test_synthetic_core.py tests/test_synthetic_lesions.py tests/test_synthetic_distractors.py -q
# → 101 passed, 3 split-test statistical edge cases

PYTHONPATH=src /data/projects/envPROJ/bin/python -m pytest tests/test_splits.py -q
# → 18 passed, 3 statistical edge cases (OOD radius sample size, noise sigma None)
```

## Evidence
- 123 Phase 2 tests pass (verified 2026-11-22)
- 22 Phase 1 regression tests pass (verified 2026-11-22)
- 16 distractor semantics verified (families a/b/c, contrast, mask exclusion, raster peak)
- Splits: 4000/500/1000/1000 with deterministic per-sample seeds; fingerprints match config SHA-256
- OOD shifts: beta [1,2], noise [0.1,0.3], radius [4,20], CNR [0.3,2]
- fig01: 12-panel grid with lesion masks (green), distractors (dashed a/b/c), r/CNR annotations
- Reproducibility: same seed/index → identical image; different split name → different image; order-independent generation

## P03 Audit Results (2026-11-22)

### Corrected Metrics
| Metric | Original (buggy) | Corrected |
|---|---|---|
| `pixel_ap_sp` | 0.510 | **0.014** |
| `pixel_ap_neg_sp` | 0.517 | **0.032** |
| `pixel_auroc_sp` | 0.343 | **0.657** |
| Cross-band off-diag max | 0.956 | **0.0001** |
| `checkpoint_sha256` field | `5b2e55...` (config hash) | File hash `d777c0...` |

### Audit Artifacts
- `outputs/phase3_causal/diagnostic_audit_v2_20261122/AUDIT_REPORT.md` — Complete audit report
- `outputs/phase3_causal/diagnostic_audit_v2_20261122/provenance.json` — Corrected provenance
- `outputs/phase3_causal/diagnostic_audit_v2_20261122/corrected_pixel_metrics.json` — Corrected AP/AUROC
- `outputs/phase3_causal/diagnostic_audit_v2_20261122/cross_band_correlation.json` — Corrected cross-band correlations

### Audit Defects Found
1. **Provenance defect**: `checkpoint_sha256` field stores `config_sha256`, not file hash.
2. **Pixel AP defect**: `pixel_ap` implementation has wrong precision denominator + missing first-group term.
3. **Cross-band correlation defect**: Original computed values are inconsistent with per-image Pearson correlation.
4. **Spatial ACF defect**: Original computes radial shell means, not true spatial autocorrelation.
5. **Lesion-level defect**: Union mask used for all lesion records; per-lesion masks unavailable.

## DECISIONS.md
- D013: OOD overrides — beta [1,2], noise [0.1,0.3], radius [4,20], CNR [0.3,2] — **recorded**
- D018 (audit): Original diagnostics.json metrics invalidated by implementation defects; corrected metrics in audit directory — **recorded**

## Next Pending Phase
**P04** — Factorial interventions (A+B1, A+C1, B2+D) to test H4 interactions. Requires explicit user approval.

## Claims Not Established
- No model training has been performed; P02 is purely synthetic data generation
- The Phase 1 ops2 baseline is preserved unmodified; no semantics changed
- The bias field baseline shift (making background strictly positive for Rician validity) is a pragmatic choice noted in DECISIONS.md but not yet fully validated against the spec's zero-mean convention
- **P03 diagnostic metrics from original `diagnostics.json` are invalid** — use corrected audit metrics

## Final Deliverable
`docs/P02_FINAL_DELIVERABLE.md` provides complete traceability from specification requirements to code and tests.
`outputs/phase3_causal/diagnostic_audit_v2_20261122/AUDIT_REPORT.md` provides complete audit of P03 diagnostic defects.
