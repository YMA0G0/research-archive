# Youssef Magdy — Research Archive

**Author:** Youssef Magdy  
**GitHub:** [@YMA0G0](https://github.com/YMA0G0)

This repository is a curated public snapshot of selected research notes, source code, and project documentation in computational imaging and mathematical methods for medical image analysis.

It is an archive, not a claim that every included project is complete, executable, independently validated, or clinically evaluated. Read each subproject's technical README and status notes before relying on it.

## Repository architecture

The directories under research/ are **subprojects inside this repository**, not independent Git submodules. They preserve distinct code and research lines; shared terminology does not imply a shared implementation or dependency graph.

| Subproject | Location | Technical contents | Public status |
|---|---|---|---|
| SKIPLAB | research/skiplab/ | 2D U-Net, segmentation objectives, exact sign-flip and Holm helpers | Selected source snapshot; no full experiment/data package |
| PDO lesion framework | research/src/pdo_lesion/ | Synthetic data generator, training-loop fragment, CLI and theory-check source | Partial source; imported model/ops/utils/eval packages are missing |
| PDOV3 | research/PDOV3/ | CNN-conditioned scale-dependent PDO specification, decision records, bytecode inspection scripts | Design archive; full detector implementation is not included |
| LessIO | research/synthetic_exp_lessio/ | Legacy learned-symbol experiment configuration | README + config only; not runnable |
| Research tools | research/tools/ | Process inspection/signalling, Tversky feasibility check, source hash gate | Three selected standalone utilities |

### Architecture at a glance

\`\`\`mermaid
flowchart TD
    ROOT[Research archive] --> S[SKIPLAB]
    ROOT --> P[PDO lesion source snapshot]
    ROOT --> V[PDOV3 design archive]
    ROOT --> L[LessIO configuration archive]
    ROOT --> T[Research tools]
    S --> SM[U-Net + losses + exact statistics]
    P --> PM[Synthetic data + partial training code]
    V --> VM[PDO symbol specification + reconstruction utilities]
    L --> LM[Legacy experiment parameters]
    T --> TM[Independent system and research utilities]
\`\`\`

For equations, tensor interfaces, per-project flow diagrams, dependencies, and known omissions, start with each subproject README.

## Important scope notes

- This repository is a curated subset. It is not the complete private working archive.
- WSG research source/results and the separate literature-review collection are **not included** in this public snapshot.
- The presence of a project directory or README does not imply that its implementation is complete.
- No clinical utility, diagnostic performance, or external reproducibility claim is made by this archive.
- Dataset files, patient identifiers, images, masks, mappings, model checkpoints, and patient-specific outputs are excluded.
- No BrainMetShare data or permission-dependent material is licensed or redistributed here.

## Reproducibility

Reproducibility is project-specific. Some directories are documentation-only or incomplete, and some code depends on modules, data interfaces, or external local paths that are not part of this public snapshot. Do not assume that a command mentioned in an older note is currently executable. Check the current tree, dependencies, and project README before attempting a run.

No benchmark result should be treated as independently verified solely because it appears in historical notes. Dataset-specific results are not included as a public performance claim.

## Directory naming

The current project-directory names were reviewed against their own README files, configuration labels, and internal references. No directory name was conclusively identified as an accidental spelling error:

- skiplab is the established Python package name.
- PDOV3 is the project identifier used by its documentation.
- synthetic_exp_lessio is the established legacy LessIO path and appears in its own configuration.
- pdo_lesion is the package name used by the source imports.

These names are therefore preserved. Renaming them without evidence would risk breaking imports, paths, and historical references.

## Citation

See [CITATION.cff](CITATION.cff) for repository citation metadata. No DOI is asserted here.

## Licensing and reuse

The repository is publicly viewable, but **no explicit open-source license is granted at this time**. Public availability is not a grant of permission to copy, modify, redistribute, or commercially use the contents. Third-party components remain subject to their own applicable terms and notices. Preserve existing attribution and copyright notices.

Do not infer an MIT, Apache-2.0, GPL, or public-domain license from the repository being public.
