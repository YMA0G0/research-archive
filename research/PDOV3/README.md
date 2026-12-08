# PDOV3 — Archived Project Snapshot

## Overview

PDOV3 is an archived PDO-related reconstruction project. The public directory contains project documentation, specification and decision records, a `pyproject.toml`, and two Python scripts:

- `reconstruct_engine.py`
- `reconstruct_disassembly.py`

The presence of these files does not establish that the full historical implementation, all dependencies, or every referenced artifact is included.

## Research context

The project documentation describes a staged reconstruction process involving signal/frequency analysis, gain modulation, and symbolic aggregation. Treat these as the project's documented design intent. Verify each claimed operation against the included source before relying on it.

## Current public scope

The directory is a partial archival snapshot. Historical documentation may refer to modules, data, or outputs that are not present in the public tree. No complete end-to-end reproduction claim is made.

No patient data, BrainMetShare images, masks, patient identifiers, checkpoints, or patient-specific predictions are distributed by this repository.

## Reproducibility and validation

Inspect the project metadata and both scripts to determine actual dependencies and command-line behavior. Do not infer a working reconstruction pipeline from historical documentation alone. This archive does not assert independent reproduction, peer review, clinical validity, or diagnostic performance.

## Further reading

The detailed project documents in `docs/` preserve specifications, decisions, experiment notes, and handoff context. They should be read as project records, not as independent verification of every historical claim.
