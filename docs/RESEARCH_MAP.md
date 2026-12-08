# Research Map

This map describes only material present in the current public repository tree. It does not describe the author's complete research portfolio. All paths below are directories within this repository; none is a Git submodule.

## Included subprojects

| Area | Location | Technical entry point | Current public status |
|---|---|---|---|
| SKIPLAB | research/skiplab/ | [README](../research/skiplab/README.md), model.py, losses.py, stats_exact.py | Selected implementation files: U-Net, losses, exact statistical helpers |
| PDO lesion framework | research/src/pdo_lesion/ | source under `research/src/pdo_lesion/` (data/models/ops/eval/utils/train/run) and tests in `research/tests/pdo_lesion/` | Updated in v0.2.0; safe synthetic validation available |
| PDOV3 | research/PDOV3/ | [README](../research/PDOV3/README.md), docs/AUTHORITATIVE_SPEC.md | Mathematical design and decision archive; full implementation absent |
| LessIO legacy line | research/synthetic_exp_lessio/ | [README](../research/synthetic_exp_lessio/README.md), config.json | Configuration-only snapshot; not runnable |
| Research utilities | research/tools/ | [README](../research/tools/README.md) | Three standalone utilities with distinct dependencies and assumptions |
| PDO-lesion tests | research/tests/pdo_lesion/ | pytest test files | Test source is present; passing status is not asserted |

## Architectural separation

These directories are related by broad research themes, but they are not one unified software framework. In particular:

- SKIPLAB's U-Net and loss implementations are not the missing PDO model/operator implementation.
- The PDOV3 specification documents a proposed CNN-conditioned PDO; it does not prove that the partial source tree in research/src/pdo_lesion/ implements it.
- LessIO's configuration names a learned-symbol experiment, but its implementation and outputs are not included.
- The utilities under research/tools/ are independent scripts, not a common runtime pipeline.

See the per-project README files for equations, architecture diagrams, tensor/data flow, and reproducibility limitations.

## Explicitly not included

- WSG research source code and results.
- The separate literature-review collection.
- BrainMetShare images, masks, identifiers, mappings, checkpoints, and patient-specific outputs.
- Registration/deformation research materials not present in the current tree.

## Interpretation

The repository is an archive. Inclusion should not be read as a claim of completeness, reproducibility, peer review, or clinical validity. Historical specifications and experiment notes are project records; they are not independent verification that the described implementation or results exist in this public snapshot.
