# Tools and Experimental Infrastructure

## Overview

This subpackage provides generic utilities and feasibility checks used across
the included research projects. All tools are implemented to be dataset-agnostic
and functional without restricted data.

## Included Components

| Tool | Purpose | Independence |
|------|---------|-------------|
| `procutil.py` | Process safety utilities: find and signal real running jobs (not the searching shell). Enforces that a process is only a candidate if its `argv[0]` is the interpreter (python/bash/node/etc.), not a shell command that appears in its own command line. | Fully generic; no dataset dependency. |
| `feasibility_tversky.py` | Optimization feasibility checks: phase-dependent Tversky gain/loss analysis for symbolic operator feasibility. Includes B5/B6 seed-sensitive collapse analysis and BCE-collapse analysis. | Algorithm is generic; running requires synthetic data (see Reproducibility). |
| `source_manifest.py` | Source-only change gate: verifies that source code changes are legitimate; reads and validates source manifest configurations. | Generic source verification; no dataset dependency. |
| `audit_normalization.py` | Per-slice image variance audit: generic variance computation across slices. Algorithm is generic; running requires restricted data access (note in Limitations). | Algorithm generic; data dependency noted. |

## Component Details

### `procutil.py`

- **Function**: Find and signal running jobs by process `argv[0]`.
- **Key rule**: A process is only a candidate if its `argv[0]` is the interpreter
  (`python`, `bash`, `sh`, `sleep`, `node`, `setsid`, `nohup`), i.e. it is a
  real running job and not the command that is doing the searching.
- **Input**: Substring to match against `argv`.
- **Output**: Matching process identifiers or `None`.

### `feasibility_tversky.py`

- **Purpose**: Tversky-gain feasibility analysis across experimental phases.
- **Phase-dependent behavior**:
  - **B5 collapse**: Single seed; collapsed nPred=0; +8 params; OOM. Cost-infeasible to replicate; no Dice-trained B5 control.
  - **B6 seed 28 collapse**: Raw U-Net control; seed 28 n_pred=7 Dice 0; 4/5 seeds learned Dice 0.3189–0.3800. Collapse is seed-sensitive.
  - **BCE collapse**: Cannot separate "WSG no help" from "head can't emit lesions under BCE." Front-end still learned bounded gains but cannot distinguish the cause.
- **Limitations**: Some phase-dependent behaviors require restricted data access to reproduce; algorithmic descriptions are generic.

### `source_manifest.py`

- **Purpose**: Read and validate source manifest configurations.
- **Function**: Reads YAML/JSON source manifests and validates that expected
  source files and directories exist and are properly configured.

### `audit_normalization.py`

- **Purpose**: Compute per-slice image variance for audit purposes.
- **Algorithm**: Generic variance computation; does not depend on dataset-specific
  values. However, running the audit requires access to the target image data,
  which may be restricted.

## Limitations

- `audit_normalization.py`: Algorithm is generic, but running it requires
  restricted data access. The variance computation itself is dataset-agnostic.
- `feasibility_tversky.py`: Some phase-dependent collapse behaviors are described
  based on analysis of restricted experiments; algorithmic descriptions are
  generic.
- No tool in this subpackage requires BrainMetShare or any restricted dataset
  for its core algorithmic operation.

## Reproducibility

```bash
# Verify procutil finds interpreter-based jobs
python -m tools.procutil "my_job_substring"

# Verify feasibility analysis (synthetic data recommended)
python -m tools.feasibility_tversky --check synthetic

# Verify source manifest
python -m tools.source_manifest --validate

# Verify audit normalization (requires data access)
python -m tools.audit_normalization --data /path/to/images
```

## Relationship to Other Projects

- **skiplab**: `procutil.py` provides process safety for experiment pipelines;
  `feasibility_tversky.py` shares optimization methodology inspiration.
- **PDO lesion framework** (`src/pdo_lesion/`): Independent; no code dependency.
- **PDOV3** (`PDOV3/`): Independent; no code dependency.
- **All projects**: These tools are used across the archive for experiment
  pipeline management, feasibility checking, and source validation.