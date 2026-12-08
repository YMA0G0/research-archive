# Synthetic Experiments — LessIO (Legacy Configuration Snapshot)

## Scope and status

LessIO is retained as a legacy research line. The current public directory contains exactly two files: this README and config.json. It does **not** include the experiment implementation, generated datasets, result files, or tests. It is therefore a configuration/documentation archive, not a runnable experiment.

The name LessIO is the historical project label used in the archived paths and notes. It is not being treated as an accidental misspelling, so the directory name remains unchanged.

## 1. Research context

The configuration records an experiment around learned, image-conditioned symbol features for lesion-oriented analysis. It specifies patch and feature-extraction settings, directional and frequency partitions, a learned-symbol parameter block, regularization coefficients, training settings, and a set of named experimental arms (R0–R9).

The configuration is evidence of recorded experimental parameters only. It does not provide enough implementation detail to reconstruct the exact symbol operator, its forward equation, the meaning of each arm, or the complete data-processing sequence. No mathematical operator is asserted here beyond what can be established from the configuration.

## 2. Configuration map

| Configuration group | Recorded parameters | Technical role indicated by the names |
|---|---|---|
| Data and paths | dataset root, output paths, development/test patient counts, split seeds | Data provenance and experiment output organization |
| Patch sampling | image size, maximum slices per patient, negative centres per slice, patch size | Spatial sampling configuration |
| Normalization and preprocessing | brain z-score normalization, blur sigma, outside-fraction threshold | Input preprocessing controls |
| Frequency/direction descriptors | directional sectors/bins, band edges in cycles/mm, orientation bins | Directional and frequency feature partitioning |
| Handcrafted descriptors | DoG scales, LBP bins, phase scales, histogram bins | Recorded feature-extraction settings |
| Matching and evaluation | matching caliper, distractor percentile, bootstrap count, split count | Matching and statistical evaluation controls |
| Learned symbol | orientation count, spatial scales, aggregation window, bounded coefficient, channels, dilations, regularization, learning rate, epochs | Model hyperparameter record; exact operator implementation is absent |
| Part-0 thresholds | symbol-correlation, regime-inferability, permutation-sanity thresholds | Recorded decision thresholds |

## 3. Evidence-bounded workflow view

\`\`\`mermaid
flowchart TD
    CFG[config.json] --> DATA[Dataset and patient split settings]
    CFG --> PRE[Preprocessing and patch-sampling settings]
    CFG --> FEAT[Frequency, orientation, and handcrafted-feature settings]
    CFG --> LEARN[Learned-symbol hyperparameter block]
    CFG --> EVAL[Matching, bootstrap, and sanity thresholds]
    DATA -. implementation absent .-> RUN[Historical experiment runner]
    PRE -. implementation absent .-> RUN
    FEAT -. implementation absent .-> RUN
    LEARN -. implementation absent .-> RUN
    RUN -. outputs absent .-> RES[Historical results]
\`\`\`

Solid edges indicate parameter groups explicitly recorded in config.json. Dashed edges indicate stages suggested by those parameter names but whose implementation and outputs are not included in this public snapshot. This is a map of configuration intent, not a recovered or verified pipeline.

## 4. Mathematical status

The configuration names a learned symbol and includes spatial-scale, orientation, channel, dilation, and regularization parameters. However, it does not define the symbol as a mathematical function \(a(x,\xi)\), specify its input/output tensor contract, or provide the operation that consumes it. Writing a more specific LaTeX equation would therefore add unsupported assumptions.

To document the mathematics rigorously, the original authorized source code and its method/specification notes are required. Until then, the correct status is **mathematical implementation not recoverable from the public snapshot**.

## 5. Data, privacy, and reproducibility

- The configuration contains historical patient-count and path fields, but no patient images, masks, identifiers, or patient-level results are distributed here.
- Do not interpret the path placeholders as accessible data or permission to use any dataset.
- The public archive does not establish the exact split membership, execution environment, or results.
- Reproduction requires the original authorized implementation, data permissions, and recorded environment.
- No completed implementation, clinical utility, or diagnostic-performance claim is made.

## Related archive records

See ../../docs/RESEARCH_MAP.md and ../../docs/DATA_AND_ETHICS.md for the public archive boundary.
