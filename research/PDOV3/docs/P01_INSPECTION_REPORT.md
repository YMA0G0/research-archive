# P01 Inspection Report — baseline selection for Phase 2

Date: 2026-11-20. Scope: read-only inspection of the two Phase 1 implementations plus environment.
No files were modified, no Phase 1 code was executed except the ops2 test suite.

## 1. Authoritative specification integrity

```
$ sha256sum docs/AUTHORITATIVE_SPEC.md
a27011d39d417e983b770f57656d0a8136e6793adfd669346bebb456001dd72c
```
Matches the established project value. The file was not modified.

## 2. Implementations compared

| Aspect | `src/pdo_lesion/ops/` (top level) | `src/pdo_lesion/ops2/pdo-lesion/` (nested) |
|---|---|---|
| Module layout | `radial_grid`, `freq_profiles`, `gains`, `pdo`, `wavelets`, `aggregation`, `theory_checks` | `grid`, `bands`, `gains`, `pdo`, `wavelets`, `aggregate` (+ `theory_checks`, `utils/`) |
| Package root | `src/` on `sys.path` (namespace-package style) | `src/pdo_lesion/ops2/pdo-lesion/src/` (own `pyproject.toml`, `[tool.setuptools.packages.find] where=["src"]`) |
| Declared deps | torch, torchvision, numpy, scipy, matplotlib, dev: ruff/black | torch, numpy, matplotlib, pyyaml, dev: pytest/ruff/black |
| Tests | `tests/test_{radial_grid,freq_profiles,gains,pdo,wavelets,aggregation,theory_checks}.py` at repo root | `tests/test_ops.py`, `tests/test_theory.py`, `tests/test_smoke_pipeline.py` |
| Executed test evidence | none — `docs/HANDOFF.md` and `docs/EXPERIMENT_LOG.md` record `ModuleNotFoundError: No module named 'torch'` at authoring time | `outputs/phase1/pytest_log.txt`: `22 passed in 6.28s` |
| Author-reported test count | not executed | 22 |
| Public gains signature | `positive_gains(g0, gamma=1.0)`, class `GainHead`, `context_normalization(...)` | `positive_gains(g0, gamma=0.1)`, function `context_normalize(g, rho, eps)` |
| Known review findings recorded in the task | n/a (never executed, no audit) | `check_ellipticity` samples a finite grid; `check_coverage` reports `spec.sigma` as `max_spacing` |

### Re-run of the ops2 Phase 1 suite (this inspection)

```
$ cd src/pdo_lesion/ops2/pdo-lesion
$ PYTHONPATH=src /data/projects/envPROJ/bin/python -m pytest -q
......................                                                   [100%]
22 passed in 7.39s
```

Both implementations are structurally complete for Phase 1, but only the ops2 implementation is
*verified*: its suite executes and passes 22 tests in an environment that actually has PyTorch.
The top-level `ops/` implementation has never been executed in any recorded run and uses a different
public API (`GainHead`, `context_normalization`, `gamma=1.0`), so it cannot be treated as an
interchangeable baseline.

## 3. Decision

**Baseline = `src/pdo_lesion/ops2/pdo-lesion/`.** It is internally consistent, tested, and its
outputs (`outputs/phase1/`) are the only Phase 1 evidence on disk.

**Import strategy.** No files are copied or moved into the root package. The Phase 2 additions live
inside the nested package tree:

- new modules: `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/data/{__init__,config,synthetic,splits,write,fig01}.py`
- new tests:  `src/pdo_lesion/ops2/pdo-lesion/tests/test_data_config.py`, `test_synthetic_*.py`, `test_splits.py`
- new scripts: `src/pdo_lesion/ops2/pdo-lesion/scripts/{generate_data.py,run_p02.py}`
- new configs: `src/pdo_lesion/ops2/pdo-lesion/configs/{data,ood}.yaml`
- outputs: `src/pdo_lesion/ops2/pdo-lesion/outputs/phase2/`

Executed as:

```
cd src/pdo_lesion/ops2/pdo-lesion
PYTHONPATH=src /data/projects/envPROJ/bin/python -m pytest -q
PYTHONPATH=src /data/projects/envPROJ/bin/python scripts/generate_data.py --config configs/data.yaml --out outputs/phase2/data
```

Rationale: one import root, one test root, no duplicate `pdo_lesion` package, no chance of the two
`ops/` trees being mixed. The top-level `src/pdo_lesion/ops/` is left untouched.

## 4. Phase 1 APIs reused (no changes)

From `pdo_lesion.ops` / `pdo_lesion.utils` (read-only for P02):
`make_band_spec`, `radial_frequency_grid`, `wavelet_scales` (documentation of scale coverage only),
`gaussian_blur` (referenced by the bias-field construction as the same Gaussian primitive),
`utils.log.get_logger`, `utils.seed.seed_everything` (not used by the generator — see §6).

## 5. Blocking defects

None. Phase 1 as delivered under `ops2/` is internally consistent and its tests pass. Proceeding.

## 6. Phase 1 findings carried forward (not fixed in P02)

1. `theory_checks.check_ellipticity` evaluates `min` over a finite sampled `(x, xi)` grid; the returned
   number is a numerical infimum over samples, not a proof over the continuous domain. Recorded as
   `F01` in DECISIONS.md. Not required by any P02 acceptance criterion; untouched.
2. `theory_checks.check_coverage` returns `"max_spacing": spec.sigma`, i.e. the configured spacing
   rather than `max(diff(spec.centers))`. Recorded as `F02`. Untouched.
3. The generator must not use global RNG state. `utils.seed.seed_everything` mutates the global
   `random`/`numpy`/`torch` seeds, so P02 does not call it; the generator derives every stream from
   an explicit `SeedSequence` (see D010).
4. `configs/` and `scripts/` inside the nested package are empty (placeholders from P00).

## 7. Implementation plan (P02)

| # | File | Content |
|---|---|---|
| 1 | `src/pdo_lesion/data/config.py` | `GeneratorConfig`, `LesionConfig`, `DistractorConfig`, `OODGeneratorConfig`, `DatasetSpec`, frozen dataclasses + `validate()`/`__post_init__` + `to_dict()`/`from_dict()` + JSON/YAML load |
| 2 | `src/pdo_lesion/data/synthetic.py` | `SeedBook` (per-sample `SeedSequence` spawn keyed by `(dataset, index)`), GRF, anatomy blobs, smooth bias field, noise, lesion rasteriser, distractors, `SyntheticSample`, `generate_sample`, `SyntheticGenerator.generate_many` |
| 3 | `src/pdo_lesion/data/splits.py` | `SplitLayout` with disjoint seed streams, `iter_split`, `dataset_fingerprint` (SHA-256 over resolved params + seed) |
| 4 | `src/pdo_lesion/data/write.py` | deterministic `.npz` writing, per-split `manifest.json` (params, seed, SHA-256, sample count), `README.md` |
| 5 | `src/pdo_lesion/data/fig01.py` | 200 dpi PNG + PDF example grid with masks, distractor-type overlay, radius/CNR annotation |
| 6 | `src/pdo_lesion/data/__init__.py` | public re-exports |
| 7 | `tests/test_data_config.py` | config validation, OOD derivation, YAML round-trip, seed disjointness |
| 8 | `tests/test_synthetic_core.py` | shapes/dtypes/ranges, GRF spectrum slope, bias-field smoothness/range, noise model, determinism |
| 9 | `tests/test_synthetic_lesions.py` | lesion count, radius/CNR annotations, mask–annotation agreement, edge profile, ellipticity, label correctness, no-lesion fraction |
| 10 | `tests/test_synthetic_distractors.py` | (a)/(b)/(c) semantics: local contrast vs neighbourhood, not-labelled, (b) ≈ iso-intense, (c) locally anomalous |
| 11 | `tests/test_splits.py` | sizes, disjointness, reproducibility across repeated generation and worker counts, OOD parameter shifts |
| 12 | `scripts/generate_data.py` | CLI: generate splits, write npz + manifest, fig01 |
| 13 | `configs/data.yaml`, `configs/ood.yaml` | full generator parameterisation, train/val/test/OOD specs |
| 14 | docs | TRACEABILITY rows S08/S17/S37, DECISIONS D010–D014, EXPERIMENT_LOG, HANDOFF |

No model/training/eval code is touched (P02 scope). No third-party dependency is added
(`numpy`, `matplotlib` only; `pyyaml` is already declared and is used only for config loading).