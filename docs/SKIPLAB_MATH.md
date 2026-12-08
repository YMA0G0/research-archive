# Skiplab — Loss Controls, Skip-Interface Model, and Exact Inference

## Scope

The public `research/skiplab/` subset contains three modules:

- `losses.py`: a Dice+BCE baseline and Tversky-based reweighting controls.
- `model.py`: a conventional four-level 2-D U-Net, feature-tap interface, skip override, and 1×1 linear probe.
- `stats_exact.py`: exact sign-flip inference and Holm step-down adjustment.

This is a **partial research utility subset**, not a complete training/data pipeline. Dataset-coupled modules were intentionally excluded. The formulas below follow the included source; implementation details such as reduction axes and empty-slice handling matter.

## 1. Baseline objective: per-sample soft Dice + BCE

For sample (b), let (s_{bi}) be a logit, (p_{bi}=\sigma(s_{bi})), and (y_{bi}\in\{0,1\}) the target. Define

$$
TP_b=\sum_i p_{bi}y_{bi},
\qquad
Q_b=\sum_i p_{bi}+\sum_i y_{bi}.
$$

The implementation computes soft Dice only over samples containing at least one foreground pixel:

$$
D_b=\frac{2TP_b+\varepsilon}{Q_b+\varepsilon},
\qquad
\mathcal L_{\mathrm{Dice}}
=\frac{1}{|\mathcal P|}
\sum_{b\in\mathcal P}(1-D_b),
$$

where \(\mathcal P=\{b:\sum_i y_{bi}>0\}\). If the batch has no positive samples, the Dice term returns a differentiable zero. This is not the same as averaging Dice over all slices.

The BCE term is evaluated on the full batch:

$$
\mathcal L_{\mathrm{BCE}}
=\operatorname{BCEWithLogits}(s,y).
$$

The baseline composition is

$$
\boxed{
\mathcal L_{\mathrm{DiceBCE}}
=w_D\mathcal L_{\mathrm{Dice}}
+w_B\mathcal L_{\mathrm{BCE}}.
}
$$

The default weights are \(w_D=w_B=1\). The source uses \(\varepsilon=1\) for the Dice term.

## 2. Tversky / focal-Tversky control

For each positive sample, define

$$
FP_b=\sum_i p_{bi}(1-y_{bi}),
\qquad
FN_b=\sum_i(1-p_{bi})y_{bi},
$$

and

$$
TI_b=
\frac{TP_b+\varepsilon}
{TP_b+\alpha FP_b+\beta FN_b+\varepsilon}.
$$

The focal form implemented in the source is

$$
\mathcal L_{\mathrm{FT}}=
\frac{1}{|\mathcal P|}
\sum_{b\in\mathcal P}(1-TI_b)^\gamma.
$$

Defaults are \(\alpha=0.3\), \(\beta=0.7\), and \(\gamma=0.75\), with \(\alpha+\beta=1\). Since \(\beta\) multiplies false negatives, \(\beta>\alpha\) weights missed positives more heavily than false positives. The implementation supports an optional per-sample weight; `inverse_size_weight` constructs weights proportional to

$$
w_b=(A_b+\varepsilon_A)^{-r},
\qquad A_b=\sum_i y_{bi},
$$

then the Tversky module normalizes the weights over positive samples before averaging.

The `TverskyBCE` control combines this overlap term with BCE:

$$
\mathcal L_{\mathrm{TverskyBCE}}
=w_T\mathcal L_{\mathrm{FT}}+w_B\mathcal L_{\mathrm{BCE}}.
$$

**Interpretation boundary:** the repository's own module docstring describes this reweighting as a *confound control*, not as a proposed architectural fix. It is intended to test whether a measured small-lesion effect can be explained by loss weighting rather than by the encoder/skip interface.

## 3. U-Net and intervention interface

The included `UNet2D` is deliberately conventional: four encoder levels, max-pooling, a bottleneck, transposed-convolution upsampling, concatenative skip fusion, and a 1×1 output head. It does not include attention, Fourier, or wavelet blocks.

For level \(i\), the encoder feature is \(E_i\), the standard skip is \(S_i=E_i\), the upsampled decoder feature is \(U_i\), and the concatenated fusion input is

$$
F_i=\operatorname{concat}(U_i,S_i).
$$

A fusion block produces \(C_i\), which is the decoder output at that level. The forward-tap interface exports these tensors under stable names. The skip-override path replaces only \(S_i\) at a selected level and recomputes the decoder, enabling controlled interventions. A separate 1×1 `LinearProbe` maps a feature tensor to a single-channel probability map.

```mermaid
flowchart TB
    X["Input image"] --> E["Encoder: 4 levels"]
    E --> B["Bottleneck"]
    E --> S["Stored encoder skips"]
    B --> U["Upsampling decoder"]
    S --> CAT["Concatenate at each level"]
    U --> CAT
    CAT --> F["Fusion conv blocks"]
    F --> H["1×1 segmentation head"]
    F --> T["Feature taps / skip override"]
    T --> P["1×1 linear probe"]
```

## 4. Exact statistical helpers

### Exact two-sided sign-flip test

For paired subject-level effects \(v_1,\ldots,v_n\), the helper enumerates all sign assignments \(\epsilon_i\in\{-1,+1\}\) and compares the absolute signed sum with the observed absolute sum:

$$
p_{\mathrm{exact}}=
\frac{
\#\left\{\epsilon\in\{-1,+1\}^n:
\left|\sum_i\epsilon_i v_i\right|
\geq
\left|\sum_i v_i\right|-\tau
\right\}
}{2^n}.
$$

The implementation removes NaNs, uses a small numerical tie tolerance \(\tau\), and refuses enumeration above its configured maximum subject count. It enumerates sign changes, **not permutations**.

### Holm step-down adjustment

For a family of \(m\) finite raw p-values sorted as \(p_{(1)}\leq\cdots\leq p_{(m)}\), the adjusted values are

$$
\widetilde p_{(i)}
=
\min\!\left(1,
\max_{j\leq i}\{(m-j+1)p_{(j)}\}
\right).
$$

The running maximum enforces monotonicity. These helpers provide deterministic inference utilities; they do not by themselves establish that a study design, endpoint, or sampling unit is valid.

## 5. Evidence and limitations

- The public subset contains the modules above, not the full original data/training stack.
- The archive does not claim end-to-end benchmark validation for Skiplab in this release.
- The mathematical descriptions are source-aligned documentation, not a substitute for checking the exact call path and configuration used in any experiment.
- No dataset-derived patient outputs or restricted data are included.

See [Skiplab README](../research/skiplab/README.md), [research status](../RESEARCH_STATUS.md), and [archive scope](../ARCHIVE_SCOPE.md).
