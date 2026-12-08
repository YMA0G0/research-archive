# PDO Lesion Framework — Partial Source Snapshot

## Scope and status

This directory preserves selected source files for a synthetic lesion-detection pilot. It is **not a complete, runnable package** in the current public archive. The available code includes a procedural dataset generator, a training loop, a command-line entry point, and theory-check code. Several imported packages required by those files are absent.

The code's intended scientific question is whether structured multiscale operators and spatial gain modulation can improve lesion-oriented detection under low contrast, scale variation, and structured distractors. This is a research hypothesis, not an established result or a clinical claim.

## 1. Available implementation

| File | Observed responsibility |
|---|---|
| data/synthetic.py | Seeded procedural image/mask generation, metadata, split hashing, sample-grid export |
| data/filters.py | Filter utilities (inspect source for exact operators) |
| train.py | BCE-with-logits + soft Dice training, optional gain regularizers, AdamW, cosine schedule, early stopping |
| run.py | CLI orchestration, data loaders, model construction, test/OOD evaluation, run metadata |
| theory_checks.py | Numerical checks importing the PDO operator, gain, grid, and wavelet modules |

### Important dependency gap

run.py imports pdo_lesion.models, pdo_lesion.utils.*, and pdo_lesion.eval; train.py imports pdo_lesion.utils.* and pdo_lesion.eval.metrics; theory_checks.py imports pdo_lesion.ops.*. Those package paths are not present in this public directory. Consequently, the checked-in CLI and training loop cannot be treated as end-to-end executable from this snapshot. This README intentionally does not invent the missing model or operator implementation.

## 2. Synthetic data model

The generator constructs a 2D image from several components. A seeded Gaussian random field supplies structured background variation; smooth blobs provide anatomy-like structures; a smoothed random field modulates a multiplicative bias; Gaussian or Rician noise is added; lesions and non-lesion distractors are then superimposed.

The background spectrum is shaped approximately as

$$
S(f) \propto \frac{1}{\|f\|^{\beta}},
$$

where \(\beta\) is sampled from the configured range. The lesion mask uses a smooth radial transition, implemented through a sigmoid of the distance-to-centre field:

$$
M(x,y)=\sigma\!\left(\frac{r-d((x,y),(c_x,c_y))}{w}\right),
$$

where \(r\) is lesion radius and \(w\) is edge width. Positive images may contain multiple lesions; distractors are generated separately and are explicitly excluded from the lesion ground-truth mask.

Each split derives a deterministic sample seed from its configured split base and sample index. The generated sample contains image, lesion mask, image-level label, lesion radii/CNR/centres, distractor metadata, noise level, and sample index.

\`\`\`mermaid
flowchart TD
    S[Split seed + sample index] --> R[Seeded random parameters]
    R --> B[1/f^beta background field]
    R --> A[Anatomy-like smooth blobs]
    R --> F[Multiplicative bias field]
    R --> N[Gaussian or Rician noise]
    B --> I[Compose image]
    A --> I
    F --> I
    N --> I
    R --> L[Lesion geometry + CNR]
    L --> M[Lesion mask]
    L --> I
    R --> D[Distractor generation]
    D --> I
    D --> DM[Distractor mask]
    M --> O[Sample + metadata]
    I --> O
    DM --> O
\`\`\`

## 3. Training objective and regularization

The checked-in training loop uses a weighted sum of binary cross-entropy with logits and soft Dice:

$$
\mathcal{L}
=\lambda_{\mathrm{BCE}}\,
\operatorname{BCEWithLogits}(z,y)
+\lambda_{\mathrm{Dice}}\left[
1-\frac{2\sum_{u} \sigma(z_u)y_u+\epsilon}
{\sum_u \sigma(z_u)+\sum_u y_u+\epsilon}
\right].
$$

The optional gain regularizers operate on intermediate tensors returned by the model:

$$
R_{\mathrm{spatial}}
=\lambda_x\left(
\sum |\Delta_x g_0|^2+\sum|\Delta_y g_0|^2
\right),
\qquad
R_{\mathrm{scale}}
=\lambda_k\sum |g_{k+1}-g_k|^2.
$$

The training loop adds these terms only when their corresponding coefficients are positive. The model producing g0 and g is not included in this public snapshot, so these equations document the operations visible in train.py, not a verified end-to-end PDO implementation.

## 4. Actual code-level flow versus missing components

\`\`\`mermaid
flowchart TD
    C[configs/quick.yaml or synthetic.yaml] --> E[run.py CLI]
    E --> DS[data/synthetic.py]
    DS --> DL[PyTorch DataLoaders]
    E -. imports unavailable .-> MOD[models package]
    E --> TR[train.py: fit loop]
    TR -. imports unavailable .-> UT[utils: config, seed, provenance]
    TR -. imports unavailable .-> EV[eval.metrics]
    TC[theory_checks.py] -. imports unavailable .-> OP[ops: gains, grid, PDO, wavelets]
    DL --> TR
    MOD -. expected model interface .-> TR
\`\`\`

Solid edges indicate relationships visible in the included source. Dashed edges mark imported modules that are absent from this public tree. This is a source-availability diagram, not a claim that the full pipeline executes.

## 5. Reproducibility and limitations

- The configuration files define a quick smoke setup and a larger synthetic benchmark, but configuration presence does not make the missing model/operator stack available.
- The generator is procedural and seeded; its output is synthetic, not patient data.
- No test-set performance, external validation, real-MRI evaluation, or clinical utility claim is made here.
- Before execution, verify every local import and the actual CLI contract against a complete authorized source checkout.
- Do not silently replace missing modules with similarly named code from PDOV3 or SKIPLAB: the directories are separate archival units, and conceptual similarity does not establish implementation identity.

## Related records

The separate ../../PDOV3/ directory contains an authoritative design specification for a CNN-conditioned scale-dependent PDO and a pair of bytecode-reconstruction utilities. That specification is useful research context, but it is **not proof** that the missing modules in this directory implement that design.
