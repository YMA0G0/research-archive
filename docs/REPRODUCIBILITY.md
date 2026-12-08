# Reproducibility and Execution Status

## General rule

This repository is an archival snapshot, not a single installable distribution. Do not assume that commands in historical notes still work. Confirm that the referenced script, module, configuration, and dependency are present in the current tree before running anything.

## Current tree observations

| Area | Files currently present | Reproducibility statement |
|---|---|---|
| `research/skiplab/` | `README.md`, `losses.py`, `model.py`, `stats_exact.py` | Selected source files; no clean-environment test result is asserted here |
| `research/src/pdo_lesion/` | `README.md`, package initializer, data utilities, `run.py`, `train.py`, `theory_checks.py` | Partial package; referenced `ops/` and `models/` paths are absent from this public tree |
| `research/PDOV3/` | Documentation, `pyproject.toml`, `reconstruct_engine.py`, `reconstruct_disassembly.py` | Partial snapshot; no end-to-end reproduction claim |
| `research/synthetic_exp_lessio/` | `README.md`, `config.json` | Not runnable from this repository; experiment scripts are not present |
| `research/tools/` | `README.md`, `procutil.py`, `feasibility_tversky.py`, `source_manifest.py` | Selected utilities; verify command-line interfaces in source before use |

## What is not claimed

- No claim that every historical command in project notes runs against this snapshot.
- No claim that the full test suite passes in a clean environment.
- No claim of independent reproduction or peer-reviewed validation.
- No real-patient or clinical performance claim.
- No permission to obtain or redistribute restricted datasets through this repository.

## Suggested inspection workflow

1. Clone the repository and inspect the exact commit.
2. Read the README for the target subproject.
3. Confirm each imported module and referenced configuration exists in the checked-out tree.
4. Inspect dependency declarations and install only the requirements needed for the specific code.
5. Start with synthetic, non-sensitive inputs.
6. Record environment, command, seed, and output when reporting any reproduction attempt.

The absence of a reproduction recipe is intentional where the current public snapshot is incomplete. Please report corrections with exact paths and evidence rather than assuming omitted files exist.
