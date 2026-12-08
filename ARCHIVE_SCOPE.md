# Archive Scope

## Purpose

This repository is a curated public snapshot of selected research files. It is not the complete private working archive, and inclusion does not certify that a project is complete, runnable, independently reproduced, peer reviewed, or clinically validated.

## What is present

The authoritative inventory is the current Git tree on the `master` branch. The main areas are:

| Path | Observed contents | Status |
|---|---|---|
| `research/skiplab/` | README, losses, model, exact-statistics module | Selected source snapshot; verify dependencies and claims per file |
| `research/src/pdo_lesion/` | README, package initializer, data utilities, run/train/theory-check modules | Partial package; do not assume all referenced modules or commands exist |
| `research/PDOV3/` | README files, specification/decision records, project metadata, two reconstruction scripts | Archived snapshot; not certified as a complete package |
| `research/synthetic_exp_lessio/` | README and `config.json` only | Documentation/configuration snapshot, not a runnable experiment package |
| `research/tools/` | README and three Python utilities | Partial tool collection; only listed files are present |
| `research/tests/pdo_lesion/` | Test modules for the included PDO lesion material | Presence of tests does not establish that the entire suite passes in a clean environment |
| `research/configs/` | `quick.yaml` and `synthetic.yaml` | Configuration files; validate paths and consumers before use |

## Explicit omissions

- WSG research source and results are not included in this public snapshot.
- The separate literature-review collection is not included.
- BrainMetShare images, masks, patient identifiers, patient mappings, checkpoints, and patient-specific outputs are not distributed.
- Permission-dependent dataset-derived results are not represented as cleared for redistribution.
- The original private working tree and the nine existing private repositories are outside this repository.

## Reproducibility boundary

Documentation may describe historical experiments or modules that are not present in this tree. Treat such references as historical context, not evidence that the corresponding code is included. In particular, the LessIO directory contains no experiment scripts beyond its README and configuration file.

## Integrity manifest

`PUBLIC_RELEASE_MANIFEST.csv` inventories files currently present in this repository using Git blob object IDs and byte sizes. A Git blob ID is not a SHA-256 digest of the raw file. The manifest deliberately labels the field accurately and does not claim a SHA-256 audit.

## Local environment references

This public documentation does not need local filesystem paths to identify the archive's origin. Refer to repository paths and commit identifiers instead.
