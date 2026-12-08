# SKIPLAB — Segmentation and Representation Diagnostics

## Scope and status

SKIPLAB is a collection of PyTorch segmentation components and exact statistical helpers preserved from a research pilot. In this archive it is a **selected source snapshot**, not a complete package: the available files are `model.py`, `losses.py`, and `stats_exact.py`. Dataset loading, experiment orchestration, and the original project-level configuration are not included here.

The directory name `skiplab` is the project's established package name, not an identified spelling error. It is kept lowercase to match Python import conventions.

## 1. Model architecture

`model.py` implements a conventional four-level 2D U-Net. It is intentionally not an attention, Fourier, or wavelet architecture: the pilot uses an ordinary encoder–decoder as a controlled baseline. Each encoder level applies two Conv–BatchNorm–ReLU operations, followed by max pooling. The bottleneck doubles the channel width; the decoder upsamples, concatenates the corresponding encoder feature, and applies another two-convolution block.

For input $x\in\mathbb{R}^{B\times C_{in}\times H\times W}$, the encoder features are $E_i$, and the decoder update at level $i$ is

$$
U_i = \operatorname{Up}_i(H_{i+1}),\qquad
F_i = [U_i\,\Vert\,E_i],\qquad
H_i = \operatorname{ConvBlock}_i(F_i),
$$

with output logits

$$
z = \operatorname{Conv}_{1\times1}(H_0).
$$

The model exposes intermediate tensors through `return_taps=True`. In this standard concatenation U-Net, the skip tensor is the encoder output ($S_i=E_i$) and the decoder block output is the fused representation ($D_i=C_i$). `forward_with_skip_override` supports a controlled intervention that replaces one skip tensor and recomputes the decoder.

```mermaid
flowchart TD
    X[Input image] --> E0[Encoder level 0]
    E0 --> P0[Max pool]
    P0 --> E1[Encoder level 1]
    E1 --> P1[Max pool]
    P1 --> E2[Encoder level 2]
    E2 --> P2[Max pool]
    P2 --> E3[Encoder level 3]
    E3 --> P3[Max pool]
    P3 --> B[Bottleneck]
    B --> U3[Upsample level 3]
    E3 --> C3[Concatenate skip]
    U3 --> C3 --> D3[Decoder block 3]
    D3 --> U2[Upsample level 2]
    E2 --> C2[Concatenate skip]
    U2 --> C2 --> D2[Decoder block 2]
    D2 --> U1[Upsample level 1]
    E1 --> C1[Concatenate skip]
    U1 --> C1 --> D1[Decoder block 1]
    D1 --> U0[Upsample level 0]
    E0 --> C0[Concatenate skip]
    U0 --> C0 --> D0[Decoder block 0]
    D0 --> H[1x1 prediction head]
    H --> Z[Segmentation logits]
```

The model also provides `LinearProbe`, a single $1\times1$ convolution followed by sigmoid, for testing how much segmentation information is linearly accessible from a frozen feature map.

## 2. Loss functions

Let (z_b) be the logits for sample (b), (p_b=\sigma(z_b)), and (y_b\in\{0,1\}^{H\times W}) its mask. The implemented soft-Dice term excludes samples with empty target masks:

$$
\mathcal{L}_{D}
=\frac{1}{|\mathcal{B}_{+}|}
\sum_{b\in\mathcal{B}_{+}}
\left[
1-\frac{2\sum_{u}p_b(u)y_b(u)+\epsilon}
{\sum_{u}p_b(u)+\sum_{u}y_b(u)+\epsilon}
\right],
\quad
\mathcal{B}_{+}=\{b:\sum_u y_b(u)>0\}.
$$

The baseline objective combines this term with binary cross-entropy with logits:

$$
\mathcal{L}_{\mathrm{DiceBCE}}
=\lambda_D\mathcal{L}_{D}
+\lambda_B\operatorname{BCEWithLogits}(z,y).
$$

The alternative Tversky control computes

$$
TI_b=\frac{TP_b+\epsilon}
{TP_b+\alpha FP_b+\beta FN_b+\epsilon},
\qquad
\mathcal{L}_{FT,b}=(1-TI_b)^\gamma.
$$

Thus `beta > alpha` weights false negatives more heavily and makes the overlap term more recall-oriented. Optional per-sample inverse-size weighting is

$$
w_b=(A_b+\epsilon_A)^{-q},\qquad A_b=\sum_u y_b(u),
$$

followed by normalization over the non-empty samples used in the Tversky mean. The included `TverskyBCE` retains BCE because the Tversky term alone excludes lesion-free samples and therefore does not penalize foreground predictions on those samples.

## 3. Exact statistical helpers

`stats_exact.py` provides deterministic sign-flip inference and Holm step-down adjustment. For paired differences (d_1,\ldots,d_n), the exact two-sided sign-flip p-value enumerates all (2^n) sign assignments:

$$
p=\frac{1}{2^n}
\sum_{s\in\{-1,+1\}^n}
\mathbf{1}\left[
\left|\sum_i s_i d_i\right|
\geq
\left|\sum_i d_i\right|-\tau
\right].
$$

The implementation removes NaNs, refuses enumeration above its configured limit, and uses a small numerical tie tolerance. Holm adjustment sorts the finite raw p-values and applies the monotone step-down correction. These functions are statistical utilities; this archive does not include the patient-level dataset or the complete analysis pipeline.

## 4. Data flow and interfaces

```mermaid
flowchart LR
    A[Prediction logits + target masks] --> L[losses.py]
    L --> O[Scalar training objective]
    A --> S[stats_exact.py]
    S --> P[Exact p-values + Holm-adjusted values]
    X[Image tensor] --> M[model.py: UNet2D]
    M --> Z[Logits + optional intermediate taps]
    Z --> L
```

| File | Responsibility |
|---|---|
| `model.py` | Four-level 2D U-Net, intermediate taps, skip override, linear probe |
| `losses.py` | Soft Dice, BCE-with-logits, focal Tversky, inverse-size weighting |
| `stats_exact.py` | Exact sign-flip p-values, attainable p-value floor, Holm correction |

## 5. Dependencies and reproducibility boundary

The model and loss modules require PyTorch. The exact statistical helpers require NumPy. The snippets and APIs above describe the checked-in source, but a clean install-and-run workflow cannot be guaranteed from this directory alone: package metadata, the original data interface, and experiment scripts are absent. The historical data-loading path is deliberately not reconstructed here.

No BrainMetShare data, patient identifiers, checkpoints, or patient-level outputs are included. No real-data performance, clinical validity, or independent reproducibility claim is made by this source snapshot.

## Related projects

- `../src/pdo_lesion/`: a separate, partial PDO-lesion source snapshot.
- `../PDOV3/`: a documentation-heavy PDO reconstruction archive; its design specification must not be mistaken for code implemented in SKIPLAB.
- `../tools/`: selected auxiliary scripts.
