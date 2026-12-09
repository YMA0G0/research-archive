# WSG Phase 1 Frozen Specification & Synthetic Mathematical Verification — Closure Report

- Closure status: DISCOVERY
- Evidence level: synthetic mathematical verification PASS; conditional properties; confirmatory real-data evidence absent
- Data class: synthetic

## Question (2–3 sentences)
Does the frozen WSG Phase-1 specification instantiate the image-conditioned operator precisely, and which mathematical properties have been verified on synthetic tests rather than merely assumed? Which numerical fields and hypotheses remain OPEN pending later protocol freeze, human signature, and confirmatory evidence? This line concerns mathematical validity, not clinical effectiveness.

## Method (what was actually implemented, with code paths)
- Frozen transcription `synthetic_exp_clean/wsg/SPEC_v1.md`; discrepancies and proposed decisions `synthetic_exp_clean/wsg/DECISIONS.md`.
- Numeric scale-normalized Mexican hat undecimated wavelet bank, low-pass, padding, gain `γ=exp(β tanh(g̃))`, `β=ln3`, range `[1/3,3]`, zero-init, WSG-F/WSG-N normalization, Construction B/C, Construction C operator, Kohn–Nirenberg exactness, boundary modes periodic + whole-sample symmetric/DCT-I + scipy mirror + truncated-padded checks + negative distinctions, raw/WSG-F/WSG-N bounds, linearity checks, B5 coherence checks.
- Implementation: `synthetic_exp_clean/wsg/src/wsg/bank.py`, `gain.py`, `layer.py`, `coherence.py`, `boundaries.py`, `wavelets.py`, `layer_torch.py`, `coherence_torch.py`.
- Synthetic verification: `synthetic_exp_clean/wsg/tests/test_phase1_frozen_spec.py`, `test_phase4_synthetic_smoke.py`, `test_multichannel.py`, `test_baselines.py`, `test_finite_diff.py`, `test_integration.py`; measured output `synthetic_exp_clean/wsg/reports/1/phase1_measured.json`; runner `synthetic_exp_clean/wsg/scripts/run_phase1_verification.py`.
- Gate + corrections: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `CORRECTION_*.md`, `synthetic_exp_clean/wsg/reports/4/CORRECTION_*.md`, `NUMERICAL_FIELDS_REQUIRED.md`.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `synthetic_exp_clean/wsg/SPEC_v1.md` | Frozen math targets; OPEN numeric fields; non-goals | Implemented transcription |
| `synthetic_exp_clean/wsg/reports/1/phase1_measured.json` | Measured synthetic errors/tolerances, bound checks, linearity residuals, B5 checks | Executed synthetic checks |
| `synthetic_exp_clean/wsg/reports/1/GATE.md` | Synthetic PASS; confirmatory BLOCKED; honest discrepancies; unresolved numeric fields | Recorded verdict |
| `synthetic_exp_clean/wsg/reports/1/CORRECTION_B_EQ_C_IDENTITY.md` | Corrected B≡C scope/conditions | Implemented correction |
| `synthetic_exp_clean/wsg/reports/1/CORRECTION_CHANNEL_BROADCAST.md` | Multi-channel broadcasting resolution | Implemented correction |
| `synthetic_exp_clean/wsg/reports/1/CORRECTION_MULTICHANNEL_RESOLVED.md` | Multi-channel resolution evidence | Implemented correction |
| `synthetic_exp_clean/wsg/reports/1/CORRECTION_PHASE1_NUMBERS.md` | Corrected measured-number accuracy | Implemented correction |
| `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md` | Claim-ladder calibration | Implemented correction |
| `synthetic_exp_clean/wsg/reports/4/CORRECTION_INDEPENDENCE.md`, `CORRECTION_SCOPE_UPDATE.md` | Independence + scope corrections | Implemented correction |
| `synthetic_exp_clean/wsg/src/wsg/` | Actual implementation checked against spec | Implemented |

## Findings (numbered, numbers copied exactly, each with a source)
1. Synthetic Phase-1 verification passes; recorded verdict is `PASS`, while confirmatory advancement is `BLOCKED`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`)
2. Full-suite verification recorded `117 passed, 1 skipped`, including `31` Phase-1 tests, with skip noted as pre-existing optional TensorBoard reader; synthetic-only subset verification recorded `93`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `synthetic_exp_clean/wsg/reports/PROGRESS.md`, `synthetic_exp_clean/wsg/reports/TASK_GRAPH.md`)
3. Verified synthetic wavelet-bank properties: `0 ≤ ψ̂_j ≤ 1`, peak `1`, `ψ̂_j(0)=0`, `φ̂(0)=1`, `ρ_1 ≥ 0.5`, correct padding `p`, constant-response behavior away from boundaries, correct DC low-pass. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `phase1_measured.json`)
4. Verified Kohn–Nirenberg exactness on a `16×16` periodic torus with random gains; reported `kn_rel_err≈5.7e-16`, `kn_max_abs_err≈2.2e-15`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `phase1_measured.json`)
5. Verified Construction B≡C under sufficient conditions, `B_eq_C_maxdiff` ~1e-15 in synthetic checks; negative controls differ; padded-domain / misalignment / crop / low-pass / normalization conditions matter. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `CORRECTION_B_EQ_C_IDENTITY.md`)
6. Verified boundary calculus distinctions: periodic FFT multiplier; whole-sample symmetric `x̃[-m]=x̃[m]`, `x̃[N-1+m]=x̃[N-1-m]`, period `2N-2`, no repeated edge; DCT-I diagonalization; scipy `mirror`; not half-sample symmetric / DCT-II / scipy `symmetric`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `SPEC_v1.md`)
7. Verified raw & WSG-F operator bounds and conditional WSG-F bound; WSG-N growth/Lipschitz inequalities; raw & WSG-F linear in `v` for frozen `q`; WSG-N nonlinear in `v`; `q↦A_qq` nonlinear in all cases; gain range `[1/3,3]`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `SPEC_v1.md`)
8. Verified zero-init `g_tilde=0 ⇒ γ≡1`, `y=u0+Σū_j`, torch `GainCNN`, `γ_at_init=1`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `gain.py`, `layer_torch.py`)
9. Verified synthetic B5 coherence properties: non-negativity, finite per-input bounds, unit-sum kernel, matching boundary, concat `[h;log(C+ε');log(R+ε')]`, `w_j^T`, `E_{J+1}=E_J`, `R_J=E_J/(E_J+ε)`, `γ==1` at init, finite gradients; `σ_j=cρ_j`. (source: `synthetic_exp_clean/wsg/reports/1/GATE.md`, `coherence.py`, `coherence_torch.py`, `reports/3/GATE.md`)
10. Numeric fields remain OPEN, not invented: `ε`, `ε'`, `J`, `ρ_0`, `c`, `σ`, `sbar`, `sbar` artifact, matching, thresholds, `δ`, `α`, CI, bootstrap, FP/scan, XS/S/M/L, `J,ρ_0,c` validation-only grid, etc. (source: `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `SPEC_v1.md`, `reports/5/PROTOCOL_FREEZE.md`)

## Conclusion (one paragraph justifying the status)
Phase 1 closes as **DISCOVERY**: it produced supported synthetic findings about mathematical validity and implementation correctness for specific conditional properties, with corrections after independent review, while many real-data, numeric, protocol, and confirmatory questions remain open. The verified claims are deliberately narrower than H1–H5 and are not medical evidence. Conservative calibration would label mixed residual scope `INCONCLUSIVE` for overall medical impact, but this line itself has discovered validated synthetic structure.

## Limits (what this does NOT show)
- Does not prove Hörmander symbol-class membership, pseudolocality, wavefront-set preservation, ellipticity, Sobolev mapping, `q/θ` stability, discretization/continuum convergence, or learned-gain meaningfulness.
- Does not prove H1–H5, task validity, clinical validity, confirmatory superiority, or real-data improvement.
- Padded symmetric B≡C under all boundary conditions is not claimed; sufficient conditions + controls only.
- Full U-Net + B1–B7 + B5 training on real data is not in original Phase-1 scope; no TEST.
- Conditional bounds require stated assumptions; trainable implementation alone is not proof.

## Sources
- `synthetic_exp_clean/wsg/SPEC_v1.md`
- `synthetic_exp_clean/wsg/DECISIONS.md`
- `synthetic_exp_clean/wsg/reports/1/GATE.md`
- `synthetic_exp_clean/wsg/reports/1/phase1_measured.json`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_B_EQ_C_IDENTITY.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CHANNEL_BROADCAST.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_CLAIM_LADDER.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_MULTICHANNEL_RESOLVED.md`
- `synthetic_exp_clean/wsg/reports/1/CORRECTION_PHASE1_NUMBERS.md`
- `synthetic_exp_clean/wsg/reports/4/CORRECTION_INDEPENDENCE.md`
- `synthetic_exp_clean/wsg/reports/4/CORRECTION_SCOPE_UPDATE.md`
- `synthetic_exp_clean/wsg/src/wsg/bank.py`
- `synthetic_exp_clean/wsg/src/wsg/gain.py`
- `synthetic_exp_clean/wsg/src/wsg/layer.py`
- `synthetic_exp_clean/wsg/src/wsg/coherence.py`
- `synthetic_exp_clean/wsg/tests/test_phase1_frozen_spec.py`
- `synthetic_exp_clean/wsg/scripts/run_phase1_verification.py`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/TASK_GRAPH.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
