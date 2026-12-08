# PDO Lesion Framework — Archived Source Snapshot

## Research question

This project explores a PDO-related approach to lesion-oriented analysis under feature compression. Its motivation concerns whether structured multiscale operators and gain modulation can preserve or expose lesion-relevant information in learned representations.

This is a research hypothesis, not an established result or clinical claim.

## What is present

The current public directory contains:

- `__init__.py`
- `run.py`
- `train.py`
- `theory_checks.py`
- `data/__init__.py`
- `data/filters.py`
- `data/synthetic.py`

The public snapshot does not contain the `ops/` or `models/` subpackages described in earlier documentation. Therefore, do not assume that all documented framework components or commands are available or that the project runs end to end.

## Conceptual outline

The archived materials concern multiscale feature processing, operator/gain constructions, synthetic data, and theoretical checks. Exact implemented behavior must be determined from the included source files; the conceptual summary here is not a substitute for inspecting the implementation.

## Data and evaluation boundary

No BrainMetShare images, masks, patient identifiers, checkpoints, or patient-specific outputs are distributed here. This README does not claim evaluation on real patient data, clinical validation, or independent reproduction.

## Reproducibility

This is a partial source snapshot. Before attempting execution:

1. Inspect imports in the target script.
2. Verify that every imported local module exists in this repository.
3. Inspect the actual CLI arguments in the source.
4. Use only synthetic or otherwise authorized inputs.

No executable command is guaranteed by this README. Missing modules must not be silently substituted or assumed to exist.

## Related documentation

See [archive scope](../../../ARCHIVE_SCOPE.md), [research map](../../../docs/RESEARCH_MAP.md), and [reproducibility notes](../../../docs/REPRODUCIBILITY.md).
