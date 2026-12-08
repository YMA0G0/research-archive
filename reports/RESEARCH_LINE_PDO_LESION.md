# Research Line: PDO-Lesion Synthetic Pilot

## 1. Research question
Can a spatially parameterized, image-conditioned PDO-style operator be implemented as a testable synthetic lesion-detection model with inspectable math/code behavior?

## 2. Original hypothesis (as inherited from project docs)
Image-conditioned spectral/spatial operator structure may improve lesion-like detection over simpler baselines. This release does **not** claim the hypothesis was clinically validated.

## 3. Mathematical / computational formulation
Implemented operator (code-level, M0 default path):

$$
z_k(v)=\operatorname{crop}\!\left(\mathcal{F}^{-1}\!\left(h_k^{(p)}(\xi)\,\widehat{\operatorname{pad}(v)}(\xi)\right)\right), \qquad
A(v;q)(u)=\operatorname{Re}\!\left(\sum_{k=1}^{K} \tilde g_k(u;q)\,z_k(v)(u)\right).
$$

- $\widehat{\cdot}$ / $\mathcal{F}^{-1}$: discrete FFT / inverse FFT (`rfft2`/`irfft2`, `norm="ortho"` in code).
- $h_k(\xi)=\langle\xi\rangle_\kappa^m\Phi_k(\log\langle\xi\rangle_\kappa)$: radial log-frequency symbol/profile bank (M0 uses $m=0$, $pad=0$).
- $\tilde g_k(u;q)$: image-conditioned spatial gain maps (CNN on $q$, $q=x$ by default), positive/context-normalized in spatial domain.
- Ordering: Fourier-domain multiplication ($h_k \cdot \widehat{v}$), inverse FFT to spatial field, then spatial gain multiplication/sum.
- Downstream: wavelet coefficients $W_j(A)$, aggregation $S$, affine readout to logits.

Synthetic data is procedurally generated (`research/src/pdo_lesion/data/synthetic.py`) with controlled lesion/distractor/background parameters.

## 4. Architecture / algorithm
```mermaid
flowchart LR
  I[Synthetic image] --> D[Data/sample tensors]
  D --> OP[PDO operator + profiles/gains]
  OP --> AGG[Aggregation/readout]
  AGG --> P[Prediction/logits]
  P --> E[Pytest assertions / synthetic metrics]
```

## 5. Experimental design
- Synthetic unit/integration tests covering data, ops, models, theory checks, and training-path smoke behaviors.
- No real-patient data. No training campaign run during remediation.

## 6. Data provenance
- Synthetic only. No BrainMetShare data included or accessed.

## 7. Actual execution status
- **Executed:** `py_compile` on all release Python files (PASS).
- **Executed:** `PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion` (PASS, 94 passed, 7 warnings, 7.13s).

## 8. Results (traceable)
- Test suite pass is evidence of software/implementation integrity for tested synthetic behaviors.
- Warnings were non-failing (sklearn edge-case undefined precision/recall warnings; one torch scalar-conversion warning).

## 9. Negative / inconclusive findings
- No real-MRI or clinical evaluation in this release.
- No claim that synthetic pass implies diagnostic efficacy.

## 10. Known limitations
- Synthetic-only evidence.
- Limited to tested behaviors; not a complete model validation.

## 11. Reproducibility instructions
See `../../REPRODUCIBILITY.md`.

## 12. Current research status
**Implemented; software-tested (synthetic). Not clinically/scientifically validated beyond recorded tests.**
