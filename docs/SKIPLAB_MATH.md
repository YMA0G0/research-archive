# Skiplab — Mathematical Utilities

## Scope and included modules

The public subset contains generic utilities in:

- `losses.py`: tensor-level segmentation objectives.
- `stats_exact.py`: metric and statistical helper functions.
- `model.py`: a generic U-Net implementation.

Dataset-coupled modules were intentionally excluded. This page describes the mathematical role of the included subset; it does not imply a validated end-to-end medical-imaging pipeline.

## 1. Binary segmentation notation

Let \(p_i\in[0,1]\) be a predicted foreground probability and \(y_i\in\{0,1\}\) the corresponding target for voxel/pixel index \(i\). With numerical stabilizer \(\varepsilon>0\), the soft Dice coefficient is

$$
D(p,y)=
\frac{2\sum_i p_i y_i+\varepsilon}
{\sum_i p_i+\sum_i y_i+\varepsilon},
\qquad
\mathcal L_{\mathrm{Dice}}=1-D(p,y).
$$

For logits \(s_i\), binary cross-entropy with logits is

$$
\mathcal L_{\mathrm{BCE}}=
-\frac{1}{N}\sum_{i=1}^{N}
\left[
y_i\log\sigma(s_i)
+(1-y_i)\log(1-\sigma(s_i))
\right].
$$

The logits formulation is numerically preferable to applying a sigmoid and then manually evaluating logarithms.

A common composite objective is

$$
\mathcal L=
\lambda_{\mathrm{Dice}}\mathcal L_{\mathrm{Dice}}
+\lambda_{\mathrm{BCE}}\mathcal L_{\mathrm{BCE}},
$$

where the weights are design choices, not universal constants. The exact implementation and defaults should be read from `research/skiplab/losses.py`.

## 2. Generalized Dice

For classes \(c\), a weighted overlap form is

$$
D_{\mathrm{G}}=
\frac{2\sum_c w_c\sum_i p_{ic}y_{ic}+\varepsilon}
{\sum_c w_c\sum_i(p_{ic}+y_{ic})+\varepsilon}.
$$

Inverse-volume weighting is one possible choice for \(w_c\), but it requires careful handling of absent classes and small denominators. Do not assume every implementation uses the same weighting convention; consult the source for its precise reduction and stabilization behavior.

## 3. Evaluation metrics

For a binary prediction after thresholding, define true positives, false positives, and false negatives as \(TP\), \(FP\), and \(FN\). Then

$$
\operatorname{Precision}=\frac{TP}{TP+FP},
\qquad
\operatorname{Recall}=\frac{TP}{TP+FN},
$$

and

$$
\operatorname{Dice}=\frac{2TP}{2TP+FP+FN}.
$$

ROC AUC and average precision summarize ranking behavior across thresholds; they do not specify a clinically appropriate operating point. Threshold selection must be performed on validation data under a predeclared protocol, not tuned on a sealed test set.

## 4. Utility-level architecture

```mermaid
flowchart LR
    P["Prediction tensor / logits"] --> L["Loss functions"]
    Y["Ground-truth tensor"] --> L
    P --> M["Metric helpers"]
    Y --> M
    P --> N["Generic U-Net module"]
    N --> P
    L --> O["Scalar objective"]
    M --> R["Metric / test statistic"]
```

## 5. Verification and limitations

The archive includes the generic utility files only. It does not include the omitted data-coupled feature/metric/data modules, and this release does not claim end-to-end benchmark validation for Skiplab. Mathematical definitions in this note are explanatory; implementation-specific behavior is determined by the source code.

See [Skiplab README](../research/skiplab/README.md), [research status](../RESEARCH_STATUS.md), and [archive scope](../ARCHIVE_SCOPE.md).
