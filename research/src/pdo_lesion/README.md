# PDO Lesion Framework

## Intellectual Motivation

The PDE-constrained Optimization (PDO) framework investigates whether
lesion-decodable information survives feature-stride compression in
deep segmentation architectures. This is a theoretical and synthetic
exploration of the mathematical structure of lesion-decodability, using
wavelet–symbol gain operators and synthetic data benchmarks.

The framework is motivated by the question: *Can meaningful diagnostic
information about lesion presence and location be recovered from compressed
feature representations, without access to the original high-resolution
MRI data?*

## Central Research Question

Given a frozen encoder and a PDO-based decoder, what is the minimal
representation required to achieve non-trivial lesion-decodability under
synthetic data conditions?

## Core Idea

The core idea is to apply wavelet–style multiscale operators to feature
maps from a frozen encoder, allowing adaptive symbol gain control through
a decay-controlling multiplier. The framework explores whether such
operators can isolate lesion-relevant features from background clutter
under progressive stride compression.

**Mathematical intuition**: At each feature pyramid level $l$, the framework
extracts filter bank responses $F_l \in \mathbb{R}^{H_l \times W_l \times C_l}$,
then applies learned gain fields $g_l \in \mathbb{R}^{H_l \times W_l}$ to
modulate symbol activity. The decay parameter $\lambda$ controls symbol
persistence across scales.

## Mathematical or Algorithmic Formulation

### Framework Structure

The PDO framework consists of the following stages:

1. **Feature extraction**: Extract feature maps $F_l$ from frozen encoder
   at levels $l \in \{0, 1, 2, 3\}$, where level 0 is the finest resolution.

2. **Wavelet-style gain**: Apply multiscale gain fields $g_l$ to feature maps:
   $$\tilde{F}_l = g_l \odot F_l$$
   where $\odot$ denotes element-wise multiplication and $g_l$ is parameterized
   by a decay-controlling symbol.

3. **Symbol activity**: Compute activity scores $a_l = \|\tilde{F}_l\|_1 / \sqrt{H_l W_l}$
   representing total modulated energy at each level.

4. **Decision**: Threshold activity scores to determine lesion-decodability:
   $a_l > \tau_l$ indicates lesion-decodable information at level $l$.

### Key Modules

- `ops/pdo.py`: Core PDO operator implementation
- `ops/wavelets.py`: Wavelet filter bank for multiscale decomposition
- `ops/gains.py`: Gain field generation and decay control
- `run.py`: Execution entry point for synthetic benchmarks
- `theory_checks.py`: Verification of theoretical properties

## Implementation Map

| File | Responsibility |
|------|----------------|
| `run.py` | Main entry point for synthetic benchmarks |
| `theory_checks.py` | Verification of theoretical properties |
| `ops/pdo.py` | Core PDO operator |
| `ops/wavelets.py` | Wavelet filter bank |
| `ops/gains.py` | Gain field and decay control |
| `data/synthetic.py` | Synthetic data generation (independent of BrainMetShare) |
| `models/__init__.py` | Model definitions and re-exports |

**Input**: Synthetic generated data (configurable via `configs/synthetic.yaml`)
**Output**: Activity scores, diagnostic decisions, benchmark results

## Inputs, Outputs, and Dependencies

- **Dependencies**: numpy, torch, pyproject.toml-defined dependencies
- **Fully runnable without BrainMetShare**: Yes — the framework uses only
  synthetic data generated independently.
- **Config**: `configs/synthetic.yaml` controls data generation parameters

## Relationship to Other Projects

- **skiplab**: Provides loss functions and statistical methods used in
  evaluation; no code dependency.
- **PDOV3**: Complementary reconstruction engine; related through PDO
  conceptual structure but independent implementation.
- **tools/feasibility_tversky.py**: Shares optimization feasibility
  methodology; independent implementation.

## Experimental Status and Evidence

- **Synthetic benchmarks**: Benchmarks run on synthetically generated data
  only (see `configs/synthetic.yaml`).
- **No real-data evaluation**: This framework has not been evaluated on
  BrainMetShare or any real patient data.
- **Exploratory**: The PDO concept is exploratory; results are demonstrations
  on synthetic data, not clinically validated.

## Limitations and Open Questions

- No evaluation on real MRI data or BrainMetShare has been performed.
- The decay-controlling symbol's behavior is demonstrated on synthetic data
  only; real-data validity is unknown.
- Feature encoder dependence: Results depend on the frozen encoder's
  architectural choice; encoder-seed variability is not estimated.
- The framework is theoretical/exploratory; no clinical claims are made.

## Reproducibility

```bash
# Install dependencies
pip install numpy torch

# Run synthetic benchmark with default config
python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2

# Or run theory checks
python -m pdo_lesion theory_checks --config configs/synthetic.yaml
```

See `PYTHONPATH=src $ python -m pdo_lesion.run --help` for full options.