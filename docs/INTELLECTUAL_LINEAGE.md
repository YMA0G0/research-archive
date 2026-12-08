# Intellectual Lineage

## Conceptual Sequence of Included Research

This archive preserves a curated independent subset of research contributions.
The included projects are largely independent, with targeted infrastructure
connections. No single unified theory connects all projects; rather, they
represent parallel and sequential explorations of related computational
questions in medical image analysis.

## Foundational Mathematics

- **Loss functions** (`skiplab/losses.py`): Generic segmentation loss formulations
  providing the mathematical foundation for evaluation across all included projects.
  These are the earliest-formulated components, expressed as pure functions
  independent of any particular architecture or dataset.

- **Statistical methods** (`skiplab/stats_exact.py`): Exact (non-asymptotic)
  statistical tests for segmentation performance comparison, built on the same
  mathematical foundation as the loss functions.

These two components form the mathematical substrate that later projects
reference but do not depend on code-wise.

## Algorithmic Frameworks

- **PDO lesion framework** (`src/pdo_lesion/`): Explores whether lesion-decodable
  information survives feature-stride compression using wavelet–style multiscale
  operators and adaptive symbol gain. Conceived after the mathematical utilities
  were established; no code dependency on `skiplab/`.

- **PDOV3** (`PDOV3/`): PDO reconstruction engine with multi-stage adaptive
  symbol reconstruction. Conceived as a complementary framework to the PDO
  lesion framework; independent implementation; no code dependency on
  `skiplab/` or `src/pdo_lesion/`.

These two framework projects are conceptually related (both PDO-based) but
technically independent. They share the PDO conceptual lineage but implement
different algorithmic stages and serve different analytical questions.

## Software Implementations

- **skiplab/**: Mathematical and statistical utilities (loss functions, U-Net
  architecture, statistical tests). The earliest software implementations,
  providing the core mathematical tools in runnable form.

- **tools/**: Process safety, feasibility checking, and source verification
  utilities. Generic infrastructure supporting experiment pipelines across
  projects. Developed after the core mathematical utilities.

- **tests/pdo_lesion/**: Test suite for the PDO lesion framework, providing
  synthetic test coverage for the framework's synthetic benchmarks.

## Synthetic Experiments

- **synthetic_exp_lessio/** (archived exploratory line): LessIO legacy research
  on BrainMetShare data. v1 was exploratory and incomplete (intensity-conditioned
  symbol operator never implemented). v2 was explicitly NO-GO. This archive
  preserves the historical record and the genuinely synthetic experiment scripts,
  but the line is labeled as archived exploratory, not as a current research
  direction.

- **synthetic_exp_clean/wsg/**: Was empty in the release candidate; no content
  included in the public archive.

## Infrastructure

- **configs/**: Synthetic benchmark configurations (`synthetic.yaml`, `quick.yaml`),
  providing parameterized data generation and experiment control for the PDO
  framework and synthetic experiments.

- **source_manifest.py / audit_normalization.py**: Generic source verification
  and per-slice variance audit utilities, supporting experiment pipelines
  across projects.

## Relationship Summary

The following diagram illustrates the conceptual and dependency relationships:

```
mathematical foundations     software implementations
       |                        |
       v                        v
skiplab/losses.py           pdo_lesion/ (conceptual predecessor)
  and                          ↘
skiplab/stats_exact.py           PDOV3  (independent descendant)
       |                        ↗
       +------------------------+
              tools/ (generic infrastructure)
                      |
              tests/pdo_lesion/ (synthetic test suite)

             configs/ (parameterized data gen)
                      |
             synthetic_exp_lessio/ (archived exploratory)
                              |
                      PDOV3 (independent reconstruction)

Key:
- Solid arrow: code dependency or direct reuse
- Dashed arrow: conceptual lineage or methodological inspiration
- Red label: archived exploratory line (not current primary direction)
```

No single unified theory connects all projects. Some projects are independent
research branches that share mathematical foundations (loss functions, statistical
methods) and infrastructural elements (configurations, utilities), but each
evolved independently with distinct scientific questions and experimental
methodologies.

## Exploratory Directions (Archived)

- **LessIO v1**: Intensity-conditioned symbol research on BrainMetShare data.
  Exploratory and incomplete; intensity-conditioned symbol operator never
  implemented. Excluded from active research path; preserved as historical
  record in archived form.

- **LessIO v2**: Explicitly NO-GO. Design phase only; implementation not
  authorized. Not included in the active research path.

## Supporting Infrastructure

- **CITATION.cff**: Author metadata and citation example.
- **LICENSE_STATUS.md**: Public accessibility without open-source license grant.
- **ARCHIVE_SCOPE.md**: Detailed inventory of included/omitted materials and
  rationale.
- **PUBLICATION_REPORT.md**: Full publication metadata and verification summary.

## What Has Not Been Established Experimentally

- No real MRI data (BrainMetShare or any other dataset) has been used to
  validate any included experimental results.
- No clinical claims are made for any included project.
- No peer-reviewed publication supports the reported results for the included
  projects; all are framework formulations, synthetic benchmarks, or
  exploratory analyses.
- The decay-controlling symbol behavior, PDO reconstruction quality, and
  feature encoder sensitivity across the parameter space have not been
  experimentally mapped on real data.

## Distinctions

- **Mathematical foundations**: Loss functions and statistical methods are
  formuation-level and verified on synthetic data.
- **Algorithmic frameworks**: PDO lesion framework and PDOV3 are synthetic-
  benchmark level; no real-data evaluation.
- **Software implementations**: skiplab provides the core mathematical tools;
  tools provides generic infrastructure; pdo_lesion and PDOV3 are independent
  implementations.
- **Synthetic experiments**: LessIO is archived exploratory; synthetic data
  generation is genuinely synthetic; no real-data claims are made.