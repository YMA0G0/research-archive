# PDOV3 — CNN-Conditioned Scale-Dependent PDO Design Archive

## Scope and status

PDOV3 preserves the design record for a proposed CNN-generated scale-dependent pseudodifferential operator (PDO), including an authoritative specification, decision register, experiment/handoff documents, package metadata, and two bytecode-inspection scripts.

**This directory is not the complete implementation described by the specification.** The current public tree does not contain the specified src/pdo_lesion package, operator modules, models, tests, datasets, or experiment outputs. The two Python scripts are reconstruction/disassembly utilities for a historical .pyc file; they are not the PDO detector itself.

The directory name PDOV3 is a project identifier, not a spelling error.

## 1. Mathematical design

The proposed system separates the conditioning image \(q\) from the signal \(v\) acted on by the operator. A small CNN is intended to produce one spatial gain field per log-frequency band. For angular spatial frequency \(\xi\), define

$$
\langle \xi\rangle_\kappa = \sqrt{\kappa^2+\|\xi\|^2},
\qquad
t(\xi)=\log\langle\xi\rangle_\kappa.
$$

The radial band profiles are Gaussian windows, with a terminal sigmoid profile:

$$
\Phi_k(t)=
\exp\!\left[-\frac{(t-t_k)^2}{2\sigma^2}\right],
\quad k<K,
\qquad
\Phi_K(t)=
\frac{1}{1+\exp(-(t-t_K)/\sigma)}.
$$

Let \(g_{0,k}(x)\) be the CNN-produced raw gain. Positivity and local-context normalization are specified as

$$
g_k(x)=\gamma+\operatorname{softplus}(g_{0,k}(x)),
\qquad
\widetilde g_k(x)=
\frac{g_k(x)}
{\varepsilon+(G_{\rho_k}*g_k)(x)},
$$

where \(G_{\rho_k}\) is a normalized Gaussian context kernel. The symbol is

$$
a_q(x,\xi)=
\langle\xi\rangle_\kappa^m
\sum_{k=1}^{K}\widetilde g_k(x)\Phi_k(t(\xi)).
$$

With \(h_k(\xi)=\langle\xi\rangle_\kappa^m\Phi_k(t(\xi))\), the specified separable operator is

$$
A_qv(x)=
\sum_{k=1}^{K}\widetilde g_k(x)
\mathcal{F}^{-1}\!\left[
h_k(\xi)\,\mathcal{F}(v)(\xi)
\right](x).
$$

The specification calls for reflect padding around FFT operations, followed by cropping, to reduce periodic boundary artifacts. It also defines an adaptive context-scale option \(\rho_k=c\exp(-t_k)\) and a fixed-\(\rho\) ablation.

## 2. Multiscale response and readout

A radial wavelet bank is intended to isolate annular frequency bands at scales \(s_j\). For each scale,

$$
W_{s_j}f=
\mathcal{F}^{-1}\!\left[
\widehat f(\xi)\,\widehat\psi(s_j\xi)
\right].
$$

The default non-cancelling aggregation is the \(L^p\) magnitude pool

$$
S_p(y)=
\left(
\sum_{j=1}^{J}|W_{s_j}f(y)|^p+\varepsilon
\right)^{1/p},
\qquad p=2.
$$

The design also names max pooling and signed linear summation as ablation choices. A deliberately small affine or 1×1-convolution readout maps the aggregated response to detection logits.

\`\`\`mermaid
flowchart TD
    Q[Conditioning image q] --> CNN[Small CNN]
    CNN --> G0[Raw gain maps g0,k]
    G0 --> POS[Positive gains: gamma + softplus]
    POS --> NORM[Gaussian context normalization]
    NORM --> SYM[Spatial-frequency symbol a_q(x,xi)]
    V[Signal image v] --> PDO[Apply separable PDO A_q v]
    SYM --> PDO
    PDO --> WB[Radial wavelet bank]
    WB --> AGG[Scale magnitude aggregation S_p]
    AGG --> RO[Small readout]
    RO --> Y[Pixel-level detection logits]
\`\`\`

This diagram represents the **specified design**, not modules available in the public source tree.

## 3. Intended experimental decomposition

The authoritative specification defines controls intended to isolate where any performance gain originates:

| Model | Intended role |
|---|---|
| M0 — PDOFull | Full CNN-conditioned spatial-band PDO |
| M1 — PDOIdentity | Wavelet/energy baseline with fixed unit symbol |
| M2 — PDOGlobalBands | Learned band weights without spatially varying CNN gains |
| M3 — GatingNoBands | Spatial gate without the multiband PDO structure |
| M4 — CNNOnly | CNN-only detector, parameter-matched to M0 |
| M5 — PDOLinearSum | Signed scale sum to test cancellation |
| M6 — PDOFixedRho | Fixed context scale instead of adaptive context scale |

The specification additionally proposes test-time gain interventions, frozen-feature linear probes, contribution decomposition, gain/distractor analysis, aggregation ablations, and numerical checks for frequency coverage, reality, ellipticity, gradients, and wavelet action. These are planned evaluation requirements; their presence in the specification is not evidence that the analyses were run or passed.

## 4. What is actually present

\`\`\`mermaid
flowchart LR
    SPEC[Authoritative mathematical specification] --> DOCS[Decision, experiment, and handoff records]
    META[pyproject.toml] --> ENV[Declared package metadata]
    PYC[Historical engine.pyc path] --> R1[reconstruct_engine.py]
    PYC --> R2[reconstruct_disassembly.py]
    R1 --> OUT1[Console bytecode disassembly]
    R2 --> OUT2[Per-function .disasm files]
    IMPL[Full PDO implementation] -. not included .-> SPEC
    TESTS[Specified test suite] -. not included .-> SPEC
\`\`\`

| Included item | What it supports | What it does not establish |
|---|---|---|
| docs/AUTHORITATIVE_SPEC.md | Mathematical and engineering requirements | That requirements were implemented |
| docs/DECISIONS.md | Recorded approvals, defaults, deviations, unresolved choices | Scientific validation |
| docs/EXPERIMENT_LOG.md and related records | Historical project context | Independent reproduction |
| pyproject.toml | Declared package metadata and dependencies | That package source is present |
| reconstruct_engine.py | Recursive disassembly of a specified .pyc code object | Recovery of original source code |
| reconstruct_disassembly.py | Per-function disassembly output | A functioning detector or training pipeline |

Both reconstruction scripts use hard-coded relative paths to a historical Python 3.14 bytecode location. The referenced .pyc file is not included in this archive. The scripts should therefore be treated as archival utilities and are not expected to run from this directory without the original authorized artifact and a compatible Python bytecode version.

## 5. Reproducibility boundary

- The mathematical equations above are transcribed from the authoritative design record.
- The complete operator, CNN, wavelet bank, training/evaluation pipeline, and tests are not present here.
- No benchmark result, convergence claim, real-MRI validation, or clinical utility is asserted by this directory.
- Unresolved scientific decisions in DECISIONS.md must remain visible; do not silently convert them into implementation facts.
- Do not assume that the separate partial source tree at ../src/pdo_lesion/ is identical to the missing PDOV3 implementation.

## Further reading

Start with docs/AUTHORITATIVE_SPEC.md for the complete design requirements, then docs/DECISIONS.md for the decision state and docs/SPECIFICATION_TRACEABILITY.md for the recorded traceability map.
