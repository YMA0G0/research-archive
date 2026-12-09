# WSG Phase 3/4 Synthetic Mechanism Verification — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: Implemented + Executed + Validated synthetic software/mechanism checks; no real-data or clinical evidence
- Data class: synthetic

## Question (2–3 sentences)
Are the WSG front-end, Construction C operator, bounded gains, baselines B1–B7, multi-channel behavior, B5 coherence hooks, U-Net integration, metrics, statistics, reproducibility utilities, and failure cases implemented and validated on synthetic checks? What mechanistic claims about real lesions remain unproven because no real-data or confirmatory test is used? 

## Method (what was actually implemented, with code paths)
- Multi-channel Construction C filtering per channel; gain `(B,J,H,W)` broadcast over image channels; WSG-F frozen `sbar`; WSG-N; periodic + symmetric; crop; padding; correct rejects: `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`, `wavelets.py`, `bank.py`, `boundaries.py`, `gain.py`.
- Bounded gain `bounded_gain`, `β=ln3`, range `[1/3,3]`, zero-init `WSGGain`, spatially varying vs global/fixed distinctions: `synthetic_exp_clean/wsg/src/wsg/gain.py`, `baselines.py`.
- Backbone: compact/shape-preserving U-Net, GroupNorm+ReLU, skip concat, pad/crop; `synthetic_exp_clean/wsg/src/wsg/unet.py`.
- Baselines B1 `WSGFixed`, B2 `WSGGlobalGain`, B3 `CNNFrontEndModel`, B4 `WSGModel`, B5 `WSGCoherenceModel`, B6 `ReferenceUNet`, B7 `GatedCNN`, `build_baseline`, `parameter_count`, synthetic `kwargs_for`; `synthetic_exp_clean/wsg/src/wsg/baselines.py`.
- B5 torch coherence: `E_j=G_{σ_j}*u_j²`, `C_j`, `R_j`, `E_{J+1}=E_J`, unit-sum Gaussian, matching boundary, `w_j^T`, logs, bounded gain, zero-init, gradients; `synthetic_exp_clean/wsg/src/wsg/coherence_torch.py`, `coherence.py`.
- Metrics + statistics + reproducibility: `metrics.py`, `metrics_agg.py`, `evaluate.py`, `frozen_eval.py`, `bootstrap.py`, `repro.py`, `train.py`, `frozen_eval.py`.
- Verification tests (repo `synthetic_exp_clean/wsg/tests/`): `test_phase1_frozen_spec.py`, `test_phase4_synthetic_smoke.py`, `test_multichannel.py`, `test_baselines.py`, `test_stats.py`, `test_repro.py`, `test_finite_diff.py`, `test_integration.py`, `test_boundary_comparison.py`, `test_boundary_support.py`, `test_wavelet_filtering.py`, `test_wavelet_filters.py`, `test_b5_baseline.py`, `test_train_loss_option.py`, `test_full_population_inclusion.py`, `test_obs_infrastructure.py`, `test_metrics.py`.
- Corrections: `synthetic_exp_clean/wsg/reports/4/CORRECTION_*.md`, `reports/1/CORRECTION_*.md`, `reports/3/GATE.md`, `reports/4/GATE.md`, `reports/PROGRESS.md`, `reports/BLOCKERS.md`.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/3/GATE.md` | Synthetic Phase-3 infrastructure implemented + verified; B1–B7 shapes/params/gradients; B5; not confirmatory | Executed synthetic checks |
| `reports/4/GATE.md` | Synthetic verification PASS/PARTIAL; gradient checks; synthetic blob smoke; metric checks; scope boundary | Executed synthetic checks |
| `reports/4/CORRECTION_INDEPENDENCE.md`, `CORRECTION_SCOPE_UPDATE.md` | Honest independence + scope corrections | Implemented correction |
| `reports/1/CORRECTION_*.md` | Earlier numeric/channel/B=C/claim corrections | Implemented correction |
| `tests/test_phase4_synthetic_smoke.py` | Synthetic Gaussian-blob/noise + front-end + trivial head + backward + Adam-step sanity; not medical | Executed synthetic |
| `tests/test_multichannel.py` | Multi-channel shape + gradient + broadcasting + correctness | Executed synthetic |
| `tests/test_baselines.py` | B1–B7 construction + param counts + gain distinctions + shape + zero-init + grads | Executed synthetic |
| `synthetic_exp_clean/wsg/tests/test_stats.py`, `test_repro.py`, `test_metrics.py` | Metric aggregation + patient-cluster/paired checks + reproducibility + no-lesion FP + failed + NaN + schema checks + metric contracts | Executed synthetic |
| `tests/test_repro.py` | Deterministic fixtures + canonical hash + secret strip + checkpoint meta + env + audit + commands | Executed synthetic |
| `synthetic_exp_clean/wsg/src/wsg/frozen_eval.py`, `synthetic_exp_clean/wsg/scripts/` | Frozen-eval / CLI contract paths (synthetic; no confirmatory run) | Implemented |
| `src/wsg/layer_torch.py`, `baselines.py`, `coherence_torch.py`, `unet.py`, `metrics*.py`, `train.py`, `evaluate.py`, `repro.py`, `frozen_eval.py` | Actual implementation paths | Implemented |

## Findings (numbered, numbers copied exactly, each with a source)
1. Synthetic verification commands recorded `73 passed`, `123 passed + 1 skipped`, and synthetic-only subset `93`, explicitly not real-data/full-test evidence. (source: `reports/3/GATE.md`, `reports/4/GATE.md`, `reports/PROGRESS.md`, `reports/TASK_GRAPH.md`, repo `wsg/reports/...`)
2. Construction C verified per-channel filtering; gain maps broadcast; `γ_j ⊙ ū_j`; reconstruction `y=u_0+Σγ_jū_j`; WSG-F requires `sbar`; WSG-N value-preserving `detach` checks verified. (source: `reports/4/GATE.md`, `layer_torch.py`, `test_multichannel.py`)
3. Gain maps are bounded `[1/3,3]`; `β=ln3`; `γ=exp(β tanh(g̃))`; `g̃=0 ⇒ γ≡1`; `GainCNN` last layer zero-init; body grads zero at exact zero-init but learning proceeds checked synthetically. (source: `gain.py`, `reports/4/GATE.md`, `test_baselines.py`)
4. B1–B7 are implemented synthetic baselines; B1 `WSGFixed`, B2 `WSGGlobalGain`, B3 `CNNFrontEndModel`, B4 `WSGModel`, B5 `WSGCoherenceModel`, B6 `ReferenceUNet`, B7 `GatedCNN`; param counts are verified; no equal-budget search or confirmatory run. (source: `baselines.py`, `reports/3/GATE.md`, `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `reports/BLOCKERS.md`)
5. B5 torch autograd through coherence is implemented + synthetic tested; B5 numpy verified; B5 confirmatory claims not made; numeric `ε`, `ε'`, `c`, `σ`, `sbar`, `J`, `ρ_0`, etc. remain OPEN. (source: `coherence_torch.py`, `reports/3/GATE.md`, `reports/4/GATE.md`, `reports/BLOCKERS.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`)
6. Correctness/gradient checks verified against actual code: finite differences, Construction B/C re-checks, negative controls, failure cases, unknown normalization rejection, no silent multi-channel drop, C==1 no longer required, aligned crops, symmetric padded-FFT approximations with documented scope. (source: `reports/4/GATE.md`, `reports/1/CORRECTION_MULTICHANNEL_RESOLVED.md`, `test_finite_diff.py`, `test_integration.py`, `test_multichannel.py`)
7. Original synthetic Phase-4 scope honestly excluded full U-Net segmentation smoke + full B1–B7 real-data training; corrections note some later synthetic full-pipeline smoke; no clinical result. (source: `reports/4/GATE.md`, `reports/4/CORRECTION_SCOPE_UPDATE.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`, `reports/BLOCKERS.md`)
8. Remaining blockers are confirmatory authorization + numeric/protocol freezing + independent confirmatory review + test access + compute; no TEST; no remote; no clinical. (source: `reports/BLOCKERS.md`, `reports/5/PROTOCOL_FREEZE.md`, `reports/TASK_GRAPH.md`, `reports/PROGRESS.md`)

## Conclusion (one paragraph justifying the status)
This line closes as **INCONCLUSIVE** for scientific mechanistic validity because a substantial synthetic implementation + testing layer was `Implemented`, `Executed`, and `Validated`, including corrections, but it does not itself establish H1–H5 on real medical images. Conservative calibration distinguishes `DISCOVERY` for synthetic mechanism checks from the broader unanswered clinical/confirmatory question; synthetic results are not clinical evidence. Real-data exploratory findings belong to separate lines, not to proof from synthetic tests.

## Limits (what this does NOT show)
- Does not show real-data lesion relevance, clinical utility, diagnostic accuracy, or patient outcomes.
- Does not prove learned gains are physically/geometrically/biologically meaningful or causally improve lesions.
- Does not prove mathematical properties not listed in Phase 1 (e.g. continuum convergence, ellipticity, wavefront preservation).
- Does not replace confirmatory frozen test evaluation; TEST remains sealed in real-data lines.
- Does not establish B3 parameter matching numerically; counts reported but matching not claimed.
- Does not show full standard nnU-Net equivalence for B6; it is nnU-Net-style / raw U-Net baseline, not exact nnU-Net.
- Does not copy restricted data; no restricted results are reproduced.

## Sources
- `synthetic_exp_clean/wsg/reports/3/GATE.md`
- `synthetic_exp_clean/wsg/reports/4/GATE.md`
- `synthetic_exp_clean/wsg/reports/4/CORRECTION_INDEPENDENCE.md`
- `synthetic_exp_clean/wsg/reports/4/CORRECTION_SCOPE_UPDATE.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_MULTICHANNEL_RESOLVED.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_B_EQ_C_IDENTITY.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/unet.py`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/coherence_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/gain.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics_agg.py`
- `synthetic_exp_clean/wsg/src/wsg/frozen_eval.py`
- `synthetic_exp_clean/wsg/src/wsg/bootstrap.py`
- `synthetic_exp_clean/wsg/src/wsg/repro.py`
- `synthetic_exp_clean/wsg/tests/`
