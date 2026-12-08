# Decisions and Deviations Register

For every non-trivial interpretation or deviation, record: ID/date; exact specification section; ambiguity or constraint; chosen interpretation; alternatives; mathematical/statistical consequences; whether user approval is required; affected files/tests/configs; status.

No silent changes. A change to the operator, estimand, data distribution, model capacity, evaluation, or scientific comparison is not a harmless implementation detail. Request approval when scientific meaning changes.

## Status vocabulary

- `SPEC-MANDATED`: directly required by `docs/AUTHORITATIVE_SPEC.md`; no user decision pending.
- `APPROVED`: explicitly approved by the user.
- `ACCEPTED`: accepted project-management scope decision; not a scientific result.
- `UNRESOLVED — USER APPROVAL REQUIRED`: interpretation affects scientific meaning or the training objective and has not been approved.
- `IMPLEMENTATION DEFAULT`: reasonable engineering/training default recorded for reproducibility; not an authoritative requirement and not scientifically validated.
- `ENGINEERING DEFAULT`: reproducibility/recoverability mechanism; not an authoritative requirement and not a scientific conclusion.

Explicitly approved decisions: D005, D008, D009, D010, D012, D014a, and D014b. D003, D006, D014c, and D014d remain unresolved.

## Specification-mandated requirements (no user decision pending)

| ID | Date | Spec reference | Requirement | Classification | Status | Notes / affected files |
|---|---|---|---|---|---|---|
| D001 | 2026-11-21 | Section 0, `docs/AUTHORITATIVE_SPEC.md:20` | Scale-adaptive rho uses `rho_k = c * exp(-t_k)` with default `c=3`. | SPEC-MANDATED | SPEC-MANDATED | Previously listed as PROPOSED incorrectly. No approval required. `src/pdo_lesion/ops/gains.py`, `tests/test_gains.py`. |
| D002 | 2026-11-21 | Section 2, `docs/AUTHORITATIVE_SPEC.md:41` | M0/M4 parameter counts must match within 5%. | SPEC-MANDATED | SPEC-MANDATED | Previously listed as PROPOSED incorrectly. No approval required. `src/pdo_lesion/models/`, configs. |
| D007 | 2026-11-21 | Section 0, `docs/AUTHORITATIVE_SPEC.md:23` | `linear_sum` is a signed sum over scales, expected to cancel. | SPEC-MANDATED | SPEC-MANDATED | Earlier REJECTED classification was incorrect; the specification mandates signed summation. No approval required. `src/pdo_lesion/ops/aggregation.py`, `tests/test_aggregation.py`. |

## Accepted decisions

| ID | Date | Spec reference | Decision | Classification | Status | Affected files |
|---|---|---|---|---|---|---|
| D004 | 2026-11-21 | Section 8, `docs/AUTHORITATIVE_SPEC.md:101-103` | P00 scope: structure and traceability only; no scientific code. | ACCEPTED | ACCEPTED | All. |

## Approved by explicit user decision

| ID | Date | Spec reference | Decision | Classification | Status | Rationale / affected files |
|---|---|---|---|---|---|---|
| D014a | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:48` | Use **within-sample SUM** reductions for `R_spatial` and `R_scale`. For `g0` of shape `(B,K,H,W)`, keep `dx=(padded[:,:,1:-1,2:]-padded[:,:,1:-1,:-2])/2`, `dy=(padded[:,:,2:,1:-1]-padded[:,:,:-2,1:-1])/2`, `per_pixel=dx.pow(2)+dy.pow(2)`, then `per_sample_r_spatial = per_pixel.sum(dim=(1,2,3))`, i.e. `R_b_spatial = sum_{k,x,y} per_pixel[b,k,x,y]`. For `g` of shape `(B,K,H,W)`, keep `diff=g[:,:-1,:,:]-g[:,1:,:,:]`, then `per_sample_r_scale = diff.pow(2).sum(dim=(1,2,3))`, i.e. `R_b_scale = sum_{k,x,y} diff[b,k,x,y]^2`. No averaging or normalization is applied within a sample, and `B` is not summed. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved per-sample sum semantics. This covers within-sample reduction only; it does not approve batch aggregation, activation defaults, or lambda values. `prompts/P04_TRAINING_ENGINE.md`. |
| D014b | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:48` | Aggregate the per-sample regularizers by **MEAN across the batch**: `R_batch = (1/B) * sum_b R_b`, where `R_b` is the D014a within-sample sum for that regularizer. Tensor form: `R_spatial = per_sample_r_spatial.mean(dim=0)` and `R_scale = per_sample_r_scale.mean(dim=0)`. Do not sum over `B` and do not change within-sample sums. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved batch mean aggregation. This approval does not validate lambda values or approve activation defaults. `prompts/P04_TRAINING_ENGINE.md`. |
| D005 | 2026-11-21 | Section 0, `docs/AUTHORITATIVE_SPEC.md:20` | Interpret `rho` as the Gaussian standard deviation (sigma) in pixel units. Kernel convention: on integer support `n=-r..r`, `r=ceil(4*rho)` capped by the reflect-padding limit, use `K[n]=exp(-n^2/(2*rho^2))/sum_m exp(-m^2/(2*rho^2))`; apply separably with reflect padding. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved sigma-in-pixels. This fixes the per-band context-normalization kernel scale, truncation, and normalization. `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/ops/gains.py`. |
| D008 | 2026-11-21 | Section 0, `docs/AUTHORITATIVE_SPEC.md:15,17` | Use `xi_max = pi*sqrt(2)` directly in angular-frequency units (rad/pixel). Do not introduce an ambiguous `max_freq` conversion. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved direct angular radial support. This fixes band coverage and centers. `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/ops/bands.py`, `grid.py`. |
| D009 | 2026-11-21 | Section 0, `docs/AUTHORITATIVE_SPEC.md:22` | Use unweighted discrete spatial L2 normalization of wavelets, implemented by full-FFT Parseval normalization: divide the multiplier by `sqrt(mean_over_full_fft2(|psi_hat|^2))`, yielding unit discrete spatial L2 norm at every scale. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved unweighted discrete spatial L2. Full-FFT normalization preserves Hermitian symmetry and scale-independent atom norms. `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/ops/wavelets.py`. |
| D010 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:29,47` | Use the ordinary differentiable soft-Dice formula for empty targets with `eps=1e-6`; no hard threshold and no special case. For empty target, `dice_loss = 1 - eps/(sum(p)+eps)`. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved the ordinary differentiable convention. It penalizes false-positive probability mass and preserves gradients. `prompts/P04_TRAINING_ENGINE.md`, training loss tests. |
| D012 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:47,99` | Compute `pos_weight` from training-mask pixels only: `clip(n_negative/n_positive, 1, 10)`. Raise an explicit error if training positives are zero. | USER-APPROVED INTERPRETATION | APPROVED | User explicitly approved train-only clipped ratio. No validation, test, or OOD masks may contribute. `prompts/P04_TRAINING_ENGINE.md`, training loss tests. |

## Unresolved decisions requiring explicit user approval

| ID | Date | Spec reference | Ambiguity / constraint | Proposed interpretation | Alternatives | Consequences | Status |
|---|---|---|---|---|---|---|---|
| D003 | 2026-11-21 | Section 1, `docs/AUTHORITATIVE_SPEC.md:30` | Types (b) and (c) are defined qualitatively: (b) sits on a strongly brighter local background and is not locally anomalous; (c) is locally anomalous on dim background. No operational numerical boundary is given. | UNRESOLVED. Decide an operational criterion for “strongly brighter local background” and “locally anomalous on dim background” before analyses. | Explicit local-background quantile/z-score rule; continuous anomaly score; manual classification metadata. | Classification boundary affects the coherence test and interpretation of false positives vs recall. | UNRESOLVED — USER APPROVAL REQUIRED |
| D006 | 2026-11-20 | Section 5, `docs/AUTHORITATIVE_SPEC.md:69` | `c0 = 1/(1+e)` does not define `e`. | Take `e` as Euler’s number, giving `c0 ≈ 0.2689`. | `e=0`, giving `c0=1/2`. | Changes ellipticity lower bound and pass/fail behavior. | UNRESOLVED — USER APPROVAL REQUIRED |
| D014c | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:48` | Regularizers are called optional, but “default small, ablation-able” does not determine whether they are disabled by default (`lambda=0`) or enabled with a small positive weight. | UNRESOLVED. Decide activation default separately from reduction, batch aggregation, and lambda values. | Disabled by default; enabled by default with small positive weight. | Changes whether regularization affects baseline training. | UNRESOLVED — USER APPROVAL REQUIRED |
| D014d | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:48` | Numerical `lambda_x` and `lambda_k` are not specified. Within-sample sum reductions change regularizer scale and influence. | UNRESOLVED. Do not retain, rescale, or invent lambda values. | Any positive value requires explicit justification; zero only if D014c selects disabled. | Changes optimization strength; prior `1e-4` values are not validated under per-sample sum plus batch mean. | UNRESOLVED — USER APPROVAL REQUIRED |

## Implementation and engineering defaults (not scientific requirements)

| ID | Date | Spec reference | Recorded defaults | Classification | Status | Note |
|---|---|---|---|---|---|---|
| D011 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:47` | BCE weight `1.0`; Dice weight `1.0`; soft-Dice epsilon `1e-6`. | IMPLEMENTATION DEFAULT | IMPLEMENTATION DEFAULT | Objective-combination defaults; not authoritative and not scientifically validated. `prompts/P04_TRAINING_ENGINE.md`. |
| D013 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:47` | AdamW lr `1e-3`, weight_decay `1e-4`, betas `(0.9,0.999)`, eps `1e-8`; CosineAnnealingLR with `T_max=epochs`, `eta_min=1e-5`, one step per completed epoch; gradient-clipping norm `1.0`. | IMPLEMENTATION DEFAULT | IMPLEMENTATION DEFAULT | Convergence/stability defaults; not authoritative requirements. `prompts/P04_TRAINING_ENGINE.md`. |
| D015 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:47,50` | Full-validation-split pixel AP; tied probabilities grouped as one threshold group; zero-positive validation split causes an explicit error; `min_delta=1e-4`; `patience=10`. | IMPLEMENTATION DEFAULT | IMPLEMENTATION DEFAULT | Validation/model-selection defaults; not scientifically validated. `prompts/P04_TRAINING_ENGINE.md`. |
| D016 | 2026-11-21 | Section 7, `docs/AUTHORITATIVE_SPEC.md:96` | `best.pt` and `resume.pt`; epoch-boundary resume only; canonical JSON configuration hash; checkpoint integrity and current-config compatibility verification; atomic writes with `os.replace`; one `train.log` per run directory. | ENGINEERING DEFAULT | ENGINEERING DEFAULT | Recoverability and audit mechanism; not a scientific conclusion. `prompts/P04_TRAINING_ENGINE.md`. |
| D017 | 2026-11-21 | Section 3, `docs/AUTHORITATIVE_SPEC.md:50` | Pilot validation metrics use only train/validation split directories. Pixel AUROC and image AUROC use rank-based AUROC with average ranks for tied scores; image score is the max-pooled logit as specified. Pixel AUPRC groups tied probabilities into one threshold group. Dice is computed at the validation threshold maximizing pixel Dice; threshold and Dice are reported for validation only. If a validation slice has only one image class, image AUROC is logged as `null` with a warning rather than fabricated. | IMPLEMENTATION DEFAULT | IMPLEMENTATION DEFAULT | Makes the pilot metric contract explicit without changing the specified scoring definition; no test/OOD arrays are loaded. `src/pdo_lesion/ops2/pdo-lesion/src/pdo_lesion/train/engine.py`. |

## Current blockers

D003, D006, D014c, and D014d remain unresolved and are not blockers for the approved M0/M1/M4 pilot with optional regularizers excluded. D005, D008, D009, D010, D012, D014a, and D014b are approved by explicit user decision. D001, D002, D007 are specification-mandated; D004 is accepted; D011, D013, D015, D016, and D017 are implementation/engineering defaults.
