# PDOV3

## Intellectual Motivation

PDOV3 is an independent PDO (Partial Differential Operator) reconstruction engine.
It addresses a computational problem in lesion analysis: given synthetic or
preprocessed feature data, reconstruct lesion-representative symbols through
a multi-stage adaptive process.

The motivation is to provide a self-contained reconstruction framework that
can be studied independently of any restricted dataset, allowing mathematical
and algorithmic analysis without requiring access to patient-level MRI data.

## Central Research Question

What algorithmic stages are required to reconstruct adaptive symbols from
synthetic feature data, and what are the validated and unvalidated capabilities
of such a reconstruction process?

## Core Idea

PDOV3 implements a multi-stage reconstruction process involving frequency
profile analysis, gain modulation, and symbolic aggregation. The framework
processes synthetic data through a sequence of operators that adaptively
refine symbol representations.

**Algorithmic intuition**: The reconstruction proceeds through progressive
stages, each applying a set of learned operators to refine the symbol
representation. At each stage, frequency profiles are computed, gains are
adjusted, and a decision is made whether to continue refining or to output
the current symbol estimate.

## Mathematical or Algorithmic Formulation

### Reconstruction Stages

PDOV3 implements the following computational stages:

1. **Frequency profile computation**: Compute spectral profiles of input data
   using wavelet-like filter banks to identify dominant frequency components.

2. **Gain modulation**: Apply adaptive gain fields to emphasize significant
   frequency components and suppress noise/distractors.

3. **Symbol aggregation**: Aggregate modulated representations into discrete
   symbol estimates using threshold-based clustering.

4. **Intervention and refit**: Support iterative refinement through
   intervention results and parameter matching.

### Key Mathematical Constructs

- **Frequency profiles**: Spectral density estimates per dataset/sample
- **Gain fields**: Adaptive weighting functions that emphasize significant
  components and suppress noise
- **Symbol clusters**: Discrete representations obtained through threshold-based
  grouping of modulated feature vectors
- **Provenance tracking**: JSON-backed provenance records for each reconstruction
  run, tracking parameter choices and intermediate results

### Output Structure

- **Per-lesion metrics**: Jaccard index, Dice score, false positive rate
- **Provenance JSON**: Parameter choices, intermediate results, run metadata
- **Visualization grids**: PDO prompt pack figure outputs (PNG/PDF)

## Implementation Map

| File/Module | Responsibility |
|-------------|----------------|
| `reconstruct_engine.py` | Main reconstruction entry point |
| `theory_checks.py` | Verification of reconstruction properties |
| `prompts/`: PDO prompt pack prompts and specification traces |
| `docs/AUTHORITATIVE_SPEC.md` | Authoritative specification document |
| `src/pdo_lesion/ops2/pdo-lesion/`: Secondary PDO implementation |
| `pyproject.toml` | Package configuration and dependencies |

**Input**: Synthetic generated data (via `configs/synthetic.yaml` or `ops2/pdo-lesion/configs/data.yaml`)
**Output**: Reconstructed symbols, provenance records, metric summaries

## Relationship to Other Projects

- **PDO lesion framework** (`src/pdo_lesion/`): Conceptual predecessor; independent
  implementation with different algorithmic focus.
- **skiplab**: Provides loss functions and statistical methods; no code dependency.
- **Tools** (`tools/feasibility_tversky.py`): Shares optimization methodology;
  independent implementation.

## Experimental Status and Evidence

- **Synthetic benchmarks**: Reconstruction benchmark results on synthetic data
  only.
- **No real-data evaluation**: PDOV3 has not been evaluated on BrainMetShare or
  any real patient data.
- **Theoretical analysis**: Includes theory checks and provenance-backed
  verification on synthetic data.
- **Validated capabilities**: Symbol reconstruction from synthetic feature data;
  provenance tracking; metric computation.
- **Unvalidated capabilities**: Real-data reconstruction; clinical validation.

## Limitations and Open Questions

- No evaluation on real MRI data or BrainMetShare has been performed.
- Reconstruction quality and symbol fidelity on synthetic data are documented
  but not yet compared against ground-truth (synthetic ground truth is by
  construction, not real-anatomy ground truth).
- The multi-stage refinement process has many hyperparameters; behavior across
  the full parameter space is not fully mapped.
- No clinical validation or peer-reviewed publication supports the reported
  results.

## Reproducibility

```bash
# Install dependencies
pip install numpy torch

# Run reconstruction with default config
python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2

# Or run theory checks
python -m pdo_lesion theory_checks --config configs/synthetic.yaml

# See prompts for experimental control
python -m pdo_lesion prompts --help
```