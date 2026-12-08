# AUTHORITATIVE SPECIFICATION

# TASK: Implement and rigorously evaluate a "CNN-generated scale-dependent pseudodifferential operator" (PDO) for small-lesion detection, first on synthetic data.

You are a senior ML research engineer. Build a clean, reproducible, tested PyTorch codebase. Prioritize correctness, honest evaluation, and a clear SEPARATION between what the CNN contributes and what the PDO contributes. Report negative results honestly. Do not tune on the test set.

## 0. Scientific background (the idea being tested)
Goal: detect small, low-contrast lesions in 2D images. Three design goals:
 (1) localizable and captures low-frequency signal, (2) non-attenuating aggregation (no cancellation / no frequency killed), (3) coherence: each scale/position weight is determined relative to wider image context.
Mechanism: a conditioning image q is passed through a small CNN to produce positive spatial gain maps g_k(x), one per log-frequency band k. These form a symbol
   a(x,xi) = <xi>_kappa^m * sum_k gt_k(x) * phi_k(xi),     m = 0 by default
and the operator A_q = Op(a) acts on the input image v (default self-conditioned v = q, but keep them distinct in code). Detection map = magnitude aggregation of wavelet coefficients of A_q v across scales.

### Exact definitions (implement precisely)
- Frequency grid in rad/pixel: xi = 2*pi*f, |xi| in [0, pi*sqrt(2)]. <xi>_kappa = sqrt(kappa^2 + |xi|^2). t(xi) = log <xi>_kappa. t0 = log kappa.
- Profiles: Phi_k(t) = exp(-(t-t_k)^2 / (2 sigma^2)) for 1<=k<K; Phi_K(t) = 1/(1+exp(-(t-t_K)/sigma)) (terminal sigmoid). phi_k(xi) = Phi_k(t(xi)).
- Centers must satisfy coverage: t_1 <= t0 + sigma and t_{k+1} - t_k <= sigma. Build centers automatically from (kappa, sigma, max_freq) and choose K so that t_K >= log <xi_max>; assert coverage.
- Raw gains: g0_k(x) = w_k . F(q)(x) + b_k (shared 1x1 conv head on CNN features).
- Positive gains: g_k = gamma + softplus(g0_k).
- Context normalization: gt_k(x) = g_k(x) / (eps + (G_rho_k * g_k)(x)), G a normalized Gaussian (reflect padding, separable conv). Support two modes: rho fixed (shared) and rho_k = c * exp(-t_k) (scale-adaptive, c configurable, default c=3). This is an ablation axis.
- Operator (separable form, use torch.fft.rfft2 with reflect padding to avoid periodic edge artifacts; crop after): A_q v(x) = sum_k gt_k(x) * IFFT( h_k(xi) * FFT(v) )(x), h_k = <xi>^m * phi_k.
- Wavelet bank: radial real even psi_hat supported on annulus 1/b <= s|xi| <= b (smooth Meyer-like window, b=2), scales s_j = 2^j * s0, j=1..J (choose s0, J to cover lesion radii ~2-16 px). Coefficients W_{s_j} f = IFFT(FFT(f) * psi_hat(s_j xi)). Normalize so ||psi_{s,y}||_2 is scale independent.
- Aggregation S_p(y) = (sum_j |W_{s_j}(y)|^p + eps)^(1/p), p=2 default. Make aggregation selectable: 'lp', 'max', 'linear_sum' (signed sum, expected to cancel) for ablation.
- Readout: minimal learned layer after the PDO: 'affine' (per-scale-agnostic scalar a*log(S_p+eps)+b) or 'conv1x1' over the J per-scale magnitude maps. Keep this tiny so that it cannot carry the detection by itself.

## 1. Synthetic dataset (src/.../data/synthetic.py)
Procedural, seeded, on-the-fly or cached, 128x128 float32, no external data.
- Background: Gaussian random field with power spectrum ~ 1/f^beta (beta sampled in [1.5, 3]) plus a few large smooth "anatomy-like" blobs plus multiplicative smooth bias field (acquisition artifact) plus Rician/Gaussian noise (sigma configurable).
- Lesions: 1-3 per positive image (and a configurable fraction of images with none). Radius r in [2, 14] px (log-uniform), smooth edge width random, shape Gaussian/disk/slightly elliptical. Contrast-to-noise ratio sampled in a configurable low range (e.g. 0.5-3). Return pixel mask, image-level label, radius, CNR per lesion.
- Hard negatives / distractors (critical for the coherence claim): (a) large bright structures NOT labeled lesions, (b) bright blobs of lesion-like size located on strongly brighter local background where they are NOT locally anomalous, (c) lesion-like blobs that ARE locally anomalous on dim background. A detector that responds to raw intensity should fail on (b) and (c) differently from one that uses local context.
- Fixed splits by seed: train 4000 / val 500 / test 1000 plus an OOD test set (different beta, noise, radius range extending to 16-20 px) to check generalization.
- Dataclass config for every generator parameter; save example grid.

## 2. Models (src/.../models/)
Shared interface: forward(x, return_intermediates=False) -> logits map (B,1,H,W) (+ dict of intermediates: CNN features, g0, g, gt per band, symbol envelope, A_q v, wavelet coefficients per scale, aggregated map).
Implement and name exactly:
 M0 `PDOFull`        : CNN -> gains -> PDO -> wavelet -> lp aggregation -> tiny readout. (proposed)
 M1 `PDOIdentity`    : same pipeline but a = 1 (gains fixed to 1, no CNN). Pure wavelet/energy baseline.
 M2 `PDOGlobalBands` : learned per-band scalars, NOT spatial (no CNN). Tests "spatial" part.
 M3 `GatingNoBands`  : CNN produces a single spatial gain map applied to the image/wavelet energy (no log-band structure). Tests "band" part.
 M4 `CNNOnly`        : same CNN trunk + per-pixel linear/small head; parameter-matched to M0 (report param counts; adjust width to match within 5%).
 M5 `PDOLinearSum`   : M0 but with signed linear sum over scales instead of lp magnitude.
 M6 `PDOFixedRho`    : M0 with shared rho instead of rho_k ~ exp(-t_k).
The CNN trunk is deliberately SMALL (e.g. 3-4 conv layers, 16-32 channels, limited receptive field, configurable) so it cannot trivially solve detection alone. Make capacity a config knob and include a capacity sweep (small/medium/large CNN) for M0 vs M4.

## 3. Training & evaluation (src/.../train.py, eval.py)
- Loss: BCE-with-logits (pos_weight) + soft Dice on pixel masks. AdamW, cosine schedule, grad clipping, AMP optional, deterministic seeds, early stopping on val pixel-AUPRC.
- Optional regularizers from the theory: R_spatial (sum of ||grad g0_k||^2) and R_scale (sum ||g_k - g_{k+1}||^2) with weights lambda_x, lambda_k (default small, ablation-able).
- 3 seeds minimum (5 if runtime allows); report mean +/- std (or bootstrap 95% CI) for everything.
- Metrics: pixel AUROC and AUPRC; Dice at val-optimal threshold; image-level AUROC (max-pooled logit); detection sensitivity at fixed false-positive rate per image (simple FROC with connected components); all STRATIFIED by lesion radius bins and by CNR bins, and by distractor type (a/b/c). Also evaluate on the OOD set.
- Save metrics.json + metrics.csv + a markdown summary table (params, FLOPs estimate, train time, metrics).

## 4. CNN-vs-PDO separation analyses (the key deliverable; src/.../analysis/)
Implement each as a function producing numbers AND a figure:
 (A) Test-time interventions on trained M0 (no retraining):
     - replace gt_k by 1 (kill spatial gains) -> metric drop;
     - replace gt_k by its spatial mean per band -> drop;
     - swap gt_k from a DIFFERENT random image -> drop;
     - spatially shuffle/rotate gt_k;
     - zero the CNN input noise-only image.
     A large drop under swap/shuffle but not under mean-replacement means the PDO uses position-specific information; no drop means the PDO is decorative.
 (B) Leakage probe: freeze trained CNN features F(q), train ONLY a linear 1x1 probe on them to predict lesion masks. Compare its AUC to M0's and M4's. If the probe alone nearly matches M0, the CNN is doing the detection and the PDO adds little. Report this explicitly in the summary.
 (C) Contribution decomposition table: M1 (wavelet only), M2 (+bands), M3 (+spatial gate), M4 (CNN only), M0 (full) side by side by lesion radius.
 (D) Gain behavior: histogram and std of gt_k per band; mean gt_k inside lesion masks vs background vs distractors; check whether gains respond to lesions or to background intensity/bias field (correlate gt_k with local mean intensity and with the lesion mask).
 (E) Coherence test: show gt_k and detection on distractor types (b) vs (c); quantify false-positive rate on (b) vs recall on (c) for M0 with rho_k adaptive vs fixed vs M1.
 (F) Aggregation test: lp vs max vs linear_sum, including a synthetic case with opposite-sign responses across scales to show cancellation.

## 5. Numerical verification of the theory (src/.../theory_checks.py + tests)
 - Ellipticity: min over (x, xi) of a / <xi>^m >= c0*c1 with c0 = 1/(1+e), c1 = min gamma/(eps+B_k); assert and plot the radial envelope sum_k Phi_k(t).
 - Reality: A_q v is real for real v (max imaginary part ~1e-6 before taking real).
 - Coverage assertion for the band centers.
 - Wavelet-action check: for synthetic probes psi_{s,y}, measure relative error ||A_q psi - mu_s(y) psi|| / ||mu_s psi|| and scatter-plot it against s * ||grad gt_k||_inf using the TRAINED gains. Report where the approximation holds or breaks (expected: breaks when the gain varies at the lesion scale).
 - Gradient check (torch.autograd.gradcheck on a tiny double-precision instance) through FFT, normalization, softplus.
 - Parseval / FFT-padding consistency and shape tests.
 - kappa saturation check: confirm scales larger than 1/kappa are not distinguished by the symbol.

## 6. Figures (save PNG at 200+ dpi and also PDF, to outputs/<run_id>/figures/; consistent style, colorblind-safe, labeled axes, titles, seeds noted)
 fig01_dataset_samples      : images, masks, distractor types, radius/CNR annotations.
 fig02_pipeline_walkthrough : for 3 test images, a row-wise panel: input | CNN feature (first PCs) | gt_k for each band | A_q v | |W_s| per scale | aggregated S_p | prediction | ground truth. This must visually separate the CNN stage (features, gains) from the PDO stage (operator, wavelets, aggregation).
 fig03_symbol_envelope      : the radial profile a(x, |xi|) at a lesion pixel vs a background pixel vs a distractor pixel (log-frequency axis), plus the fixed basis phi_k.
 fig04_main_results         : metric vs lesion radius (and vs CNR) for all models, mean +/- CI bands.
 fig05_intervention_results : bar chart of metric under each test-time intervention (A) and the leakage probe (B).
 fig06_decomposition        : contribution table (C) as grouped bars.
 fig07_gain_statistics      : histograms and per-region means (D).
 fig08_coherence_distractors: results on distractor types (E) with example overlays.
 fig09_aggregation          : (F), including the cancellation demo.
 fig10_theory_checks        : ellipticity envelope, wavelet-action error scatter, kappa saturation.
 fig11_training_curves      : loss/metrics per model.
 fig12_capacity_sweep       : M0 vs M4 versus CNN capacity (does the PDO advantage shrink as the CNN grows?).
Also write outputs/<run_id>/SUMMARY.md: a short honest narrative of what the numbers support and do not support (state clearly if M0 does not beat M3/M4, or if the leakage probe matches M0).

## 7. Engineering requirements
- Layout: pyproject.toml, src/pdo_lesion/{data,models,ops,train,eval,analysis,viz,utils}, configs/*.yaml (hydra or plain YAML + dataclasses), scripts/, tests/, README.md. Python >= 3.10, PyTorch >= 2.1.
- ops/ holds pure differentiable operators (radial grid, bands, gain normalization, PDO apply, wavelet bank, aggregation) with docstrings stating shapes and math. No hidden globals.
- Type hints, docstrings, logging (no stray prints), argparse/hydra CLI: `python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2`, plus `--quick` smoke mode (tiny data, 2 epochs, runs in <2 min on CPU).
- Deterministic seeding utility, checkpointing, run directory with the resolved config, git hash if available, environment info.
- Tests with pytest (all in section 5 plus operator unit tests and a smoke test of the full pipeline). Lint with ruff/black. CI-friendly.
- Runtime budget: whole benchmark on one consumer GPU in about 1-2 hours; CPU-only should work in --quick mode.
- Avoid data leakage: generator seeds disjoint across train/val/test; thresholds picked on val only.

## 8. Order of work
1. ops + unit tests + theory checks (verify the math first). 2. synthetic data + sample figure. 3. models M0-M6. 4. training/eval on --quick. 5. full runs, analyses A-F, figures. 6. SUMMARY.md with honest conclusions and a list of limitations (synthetic data, no real MRI, discretization not proven to converge, FFT boundary handling).
After each step, run the tests and show the results before moving on. If any spec item is ambiguous, choose the most conservative reading, document the choice in the README, and continue.
