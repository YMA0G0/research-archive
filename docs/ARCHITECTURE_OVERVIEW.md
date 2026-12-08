# Research Archive — Architecture Overview

This page is the technical entry point for understanding how the public archive is organized. It describes the **published subset**, not the author's full private workspace.

## 1. Repository-level architecture

```mermaid
flowchart TB
    A["Research archive"] --> B["Executable / testable subset"]
    A --> C["Documentary research lines"]
    A --> D["Release governance"]
    B --> E["PDO-lesion synthetic pilot"]
    B --> F["Skiplab utilities"]
    B --> G["Generic tools"]
    C --> H["PDOV3 documentation"]
    C --> I["LessIO historical notes"]
    D --> J["Scope + status"]
    D --> K["Manifest + audit"]
    D --> L["Data / ethics / redistribution"]
```

The groups are intentionally different: an executable package, a limited utility subset, and documentary records must not be interpreted as equivalent deliverables.

## 2. Evidence and review flow

```mermaid
flowchart LR
    S["Source snapshot"] --> C["Curated public selection"]
    C --> M["Manifest and scope checks"]
    M --> V["Safe software validation"]
    V --> R["Release evidence"]
    R --> Q["Claim bounded by evidence"]
    Q --> N["Limitations and unresolved items"]
```

A passing software test establishes only the behavior covered by that test in its recorded environment. It does not establish clinical utility, generalization to patient MRI, or scientific superiority.

## 3. Main technical lines

| Line | Public artifact | Technical role | Evidence boundary |
|---|---|---|---|
| PDO-lesion | `research/src/pdo_lesion/` | Image-conditioned spectral/spatial operator and synthetic lesion pipeline | Software-tested on synthetic cases; not clinically validated |
| Skiplab | `research/skiplab/` | Generic segmentation utilities and statistical helpers | Limited verification; no end-to-end benchmark in this release |
| PDOV3 | `research/PDOV3/` | Historical specification and decision documentation | Documentary only; no runnable validated reconstruction package claimed |
| LessIO | `research/synthetic_exp_lessio/` | Archived exploratory design record | NO-GO decision documented; no validated performance claim |

## 4. PDO-lesion computational path

```mermaid
flowchart TB
    X["Input image x"] --> Q["Conditioning image q (M0: q = x)"]
    X --> V["Signal v (M0: v = x)"]
    Q --> C["Small CNN gain head"]
    C --> G["Positive, context-normalized gains g̃ₖ(u;q)"]
    V --> FFT["Padding + 2-D FFT"]
    FFT --> H["Radial log-frequency profiles hₖ(ξ)"]
    H --> MUL["Per-band spectral multiplication"]
    FFT --> MUL
    MUL --> IFFT["Inverse FFT + crop: zₖ(v)"]
    G --> SUM["Spatial gain modulation + band sum"]
    IFFT --> SUM
    SUM --> A["A(v;q)"]
    A --> W["Radial wavelet responses"]
    W --> AGG["Magnitude aggregation"]
    AGG --> R["Minimal affine readout"]
    R --> Y["Pixel logits"]
```

For the implemented separable form,

$$
z_k(v)=\operatorname{crop}\!\left(
\mathcal F^{-1}\!\left[h_k(\xi)\,
\widehat{\operatorname{pad}(v)}(\xi)\right]\right),
\qquad
A(v;q)(u)=\operatorname{Re}\!\left[
\sum_{k=1}^{K}\widetilde g_k(u;q)z_k(v)(u)
\right].
$$

The gain field is applied **after** inverse transformation, in the spatial domain. This ordering is important: the implementation is a discrete separable image-conditioned Fourier-symbol operator, described as PDO-inspired; this wording does not assert a complete continuum PDO theory.

## 5. Where to go next

- Implementation and equations: [PDO operator notes](PDO_OPERATOR.md)
- Utility mathematics: [Skiplab notes](SKIPLAB_MATH.md)
- Documentary reconstruction line: [PDOV3 architecture notes](PDOV3_ARCHITECTURE.md)
- Evidence state: [Research status](../RESEARCH_STATUS.md)
- Scope and exclusions: [Archive scope](../ARCHIVE_SCOPE.md)
