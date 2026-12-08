# Methodology (Release Candidate)

## 1. PDO-lesion synthetic pilot (included)

### Research question
Can a spatially parameterized, image-conditioned PDO-style operator be implemented and software-tested on synthetic lesion-like data without relying on restricted patient datasets?

### Mathematical/computational formulation (as implemented)

The included code implements a **discrete, separable, image-conditioned Fourier-symbol operator** (PDO-inspired). For input $v$ (or $x$) and condition image $q$ (M0 defaults to $q=x$), per-band filtered fields are computed in Fourier space and then modulated in spatial space:

$$
z_k(v)=\operatorname{crop}\!\left(\mathcal{F}^{-1}\!\left(h_k^{(p)}(\xi)\,\widehat{\operatorname{pad}(v)}(\xi)\right)\right), \qquad
A(v;q)(u)=\operatorname{Re}\!\left(\sum_{k=1}^{K} \tilde g_k(u;q)\, z_k(v)(u)\right).
$$

where $h_k(\xi)=\langle\xi\rangle_\kappa^m\,\Phi_k(\log\langle\xi\rangle_\kappa)$ is a radial log-frequency symbol/profile bank ($m=0$ in M0 default), and $\tilde g_k(u;q)$ are spatial gain maps produced by a CNN from $q$ with positivity/context normalization ($g_k=\gamma+\mathrm{softplus}(g_{0,k})$, $\tilde g_k=g_k/(\varepsilon + G_{\rho_k}*g_k)$). Fourier multiplication is performed in frequency space; inverse FFT returns to spatial space; gain modulation and band summation are performed in spatial space.

The M0 logits path then applies radial wavelet coefficients $W_j=\operatorname{Re}\mathcal F^{-1}(\tilde\psi_j\widehat{A})$, multiscale aggregation $S(u)=(\sum_j |W_j(u)|^p+\epsilon_{agg})^{1/p}$ (default $p=2$), and an affine readout $\ell(u)=a\operatorname{sign}(S(u))\log(1+|S(u)|/\epsilon_{ro})+b$.

Synthetic lesion images/masks are generated procedurally (see `research/src/pdo_lesion/data/synthetic.py`) with configurable lesion/distractor/background parameters.

### Architecture (implemented)

```mermaid
flowchart LR
    X[Synthetic image x] --> G[Gain/feature modules]
    X --> F[FFT / spectral profiles phi_k]
    G --> P[PDO operator application]
    F --> P
    P --> A[Aggregation/readout]
    A --> Y[Logits/mask prediction]
```

### Experimental design in this release
- Synthetic-only unit/integration tests (`research/tests/pdo_lesion/`).
- Synthetic configs (`research/configs/quick.yaml`, `research/configs/synthetic.yaml`).
- No training run executed in this remediation.

### Data provenance
- No patient data. Synthetic generation only.

### Actual execution status
- Code compiled (`py_compile`) in release copy.
- Pytest suite executed in release copy: `94 passed, 7 warnings`.

### Results
- Software tests passed. This supports implementation integrity for tested synthetic behaviors, not scientific/clinical efficacy.

### Limitations
- No real-data evaluation.
- No claim of superiority over baselines in this release.
- Warnings observed during tests (non-failing).

## 2. Skiplab utilities subset (included)

Implemented generic utilities: loss functions, U-Net model definition, exact stats helpers. No data loaders or restricted-data feature/metric modules included. No end-to-end validation executed in this release.

## 3. PDOV3 documentary subset (included)

Included as historical documentation/metadata only (README, prompt pack, spec/decision/handoff docs, pyproject). Decompiler/disassembly scripts were excluded because they referenced missing bytecode/internal paths and had no safe reproducibility value.

## 4. LessIO (archived exploratory, included docs only)

Source evidence (read-only) shows design NO-GO (`synthetic_exp_lessio/GO_NO_GO.md`) and synthetic artifacts/scripts (`synth_results.json`, `synth_data.py`). Public v2 includes sanitized config/README only; no restricted-data artifacts and no validation claim.

## 5. WSG/X1/SPRH/Hyper-Head/Microlocal (not packaged as runnable lines)

These lines have mixed execution evidence in source but are excluded from this public candidate due to unresolved redistribution permissions, mixed restricted-data provenance, and/or incomplete claim verification. Their calibrated status is recorded in `RESEARCH_STATUS.md` and line reports.
