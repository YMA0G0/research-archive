# PDO-Lesion — Operator Mathematics and Execution

## Scope

This note documents the included synthetic pilot at code level. It is not a claim of clinical performance or a complete mathematical treatment of continuum pseudodifferential operators.

## 1. Inputs and conditioning

Let \(v\) denote the signal being transformed and \(q\) the image used to condition spatial gains. Keeping these symbols distinct makes the operator definition explicit. In the M0 self-conditioned path, \(v=q=x\).

## 2. Radial frequency profiles

For a discrete 2-D frequency coordinate \(\xi\), define the regularized radial frequency

$$
\langle\xi\rangle_\kappa
=\sqrt{\kappa^2+\lVert\xi\rVert_2^2},
\qquad
t(\xi)=\log\langle\xi\rangle_\kappa.
$$

A bank of radial profiles \(\Phi_k\) defines

$$
h_k(\xi)
=\langle\xi\rangle_\kappa^{m}
\Phi_k\!\left(t(\xi)\right).
$$

In the M0 default, \(m=0\). The profile bank provides frequency-selective basis responses; it does not by itself provide spatial localization.

## 3. Spectral filtering and spatial modulation

The per-band filtered signal is

$$
z_k(v)=\operatorname{crop}\!\left[
\mathcal F^{-1}\!\left(
h_k(\xi)\,
\widehat{\operatorname{pad}(v)}(\xi)
\right)\right].
$$

A conditioning network predicts raw gain fields \(g_{0,k}(u;q)\). Positivity is imposed by

$$
g_k(u;q)=\gamma+\operatorname{softplus}(g_{0,k}(u;q)),
$$

followed by context normalization

$$
\widetilde g_k(u;q)
=\frac{g_k(u;q)}
{\varepsilon+(G_{\rho_k}*g_k)(u;q)}.
$$

Here \(G_{\rho_k}\) is a normalized Gaussian smoothing kernel. The included implementation combines these components into the separable operator

$$
\boxed{
A(v;q)(u)=\operatorname{Re}\!
\left[\sum_{k=1}^{K}
\widetilde g_k(u;q)\,z_k(v)(u)\right].
}
$$

**Execution order:** pad and transform the signal; multiply by each radial profile in Fourier space; inverse-transform and crop; apply the corresponding gain in spatial space; sum across bands. The gains are not multiplied into the Fourier spectrum.

## 4. Symbol interpretation

The associated separable symbol representation is

$$
a(u,\xi;q)=\sum_{k=1}^{K}
\widetilde g_k(u;q)h_k(\xi).
$$

This is a useful representation of the implemented spatial/frequency factorization. The computational object is a finite discrete operator with a learned conditioning pathway. The archive therefore uses the qualified description **discrete image-conditioned separable Fourier-symbol operator (PDO-inspired)** rather than claiming that the code establishes all assumptions of a continuum PDO.

## 5. Detection head

The operator output is passed through a radial wavelet bank:

$$
W_j(u)=\operatorname{Re}\!
\left\{\mathcal F^{-1}
\left[\widehat\psi_j(\xi)\,
\widehat{A(v;q)}(\xi)\right](u)\right\}.
$$

The default non-cancelling magnitude aggregation is

$$
S_p(u)=
\left(\sum_{j=1}^{J}|W_j(u)|^p+
\varepsilon_{\mathrm{agg}}\right)^{1/p},
\qquad p=2,
$$

and the M0 readout is a small affine log transform,

$$
\ell(u)=a\,\operatorname{sign}(S_p(u))
\log\!\left(1+\frac{|S_p(u)|}{\varepsilon_{\mathrm{ro}}}\right)+b.
$$

The result \(\ell\) is a pixel-logit map. The wavelet aggregation and readout are downstream of the PDO-inspired operator; they should not be conflated with the operator itself.

## 6. Architecture diagram

```mermaid
flowchart TB
    X["Image x"] --> V["Signal v"]
    X --> Q["Condition q"]
    Q --> CNN["CNN gain predictor"]
    CNN --> POS["Softplus + positivity offset"]
    POS --> NORM["Gaussian context normalization"]
    V --> PAD["Pad / FFT"]
    PAD --> SPEC["Multiply by hₖ(ξ)"]
    SPEC --> INV["IFFT / crop"]
    INV --> MOD["Multiply by g̃ₖ(u;q)"]
    NORM --> MOD
    MOD --> BAND["Sum over k"]
    BAND --> WAVE["Wavelet bank"]
    WAVE --> LP["Lᵖ magnitude aggregation"]
    LP --> READ["Affine log readout"]
    READ --> LOGITS["Pixel logits"]
```

## 7. What the public evidence supports

- The included code and tests cover synthetic data generation, operator components, model paths, and selected numerical/software behaviors.
- The release recorded **94 passing tests and 7 warnings** in the documented environment.
- This supports software integrity for the tested synthetic behaviors only.
- The public release does not provide a real-MRI evaluation, a clinical validation study, or a demonstrated performance advantage over a baseline.

See [the research-line report](../reports/RESEARCH_LINE_PDO_LESION.md), [methodology](../METHODOLOGY.md), and [scientific limitations](../SCIENTIFIC_LIMITATIONS.md).
