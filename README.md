# Youssef Magdy — Research Archive

## Author

**Youssef Magdy**

GitHub: [@YMA0G0](https://github.com/YMA0G0)

This repository preserves independently authored research methods, implementations,
experiments, and methodological documentation in computational imaging, mathematical
methods for medical image analysis, lesion analysis and segmentation research,
statistical methodology, and synthetic computational experiments.

## Research Map

A concise conceptual map of the included subprojects:

| Subproject | Description | Status |
|------------|-------------|--------|
| skip lab / mathematical research utilities | Loss functions, statistical methods, generic U-Net architecture | Included |
| PDO lesion framework | Independent PDE-based diagnostic framework | Included |
| PDOV3 | PDO reconstruction engine | Included |
| Synthetic experiments — LessIO | Legacy line; v1 on BrainMetShare but v2 explicitly NO-GO | Included as archived |
| WSG — archived exploratory research | Image-conditioned multiscale multiplier research line | Included as archived |
| Tools and experimental infrastructure | Process safety, feasibility checks, source manifests | Included |

## Recommended Reading Sequence

1. **Foundations**: skip lab loss functions and statistical methods (`skiplab/losses.py`, `skiplab/stats_exact.py`)
2. **Frameworks**: PDO lesion framework (`src/pdo_lesion/`) and PDOV3 reconstruction engine (`PDOV3/`)
3. **Synthetic experiments**: Synthetic benchmark configurations (`configs/synthetic.yaml`)
4. **Tools**: Process utilities and feasibility checks (`tools/procutil.py`, `tools/feasibility_tversky.py`)
5. **Archive scope and limitations**: This document and the intellectual lineage

## Subproject Directory

Each included subproject has its own intellectual entry point (README) with motivation,
core idea, mathematical formulation, implementation map, inputs/outputs, limitations,
and reproducibility instructions. See the individual subproject directories for details.

## Reproducibility

All included code is structurally valid and can be inspected without requiring
restricted datasets. Synthetic data or generic example inputs are used where
execution requires data. Components that depend on the excluded
`skiplab/data.py` module (feature extraction, connected-components metrics) are
documented as unavailable without restricted data.

**Dependencies unavailable without restricted data:**
- `skiplab/features.py` — depends on `LesionSliceDataset` from `skiplab/data.py` (HOLD)
- `skiplab/metrics.py` — depends on `connected_components` from `skiplab/data.py` (HOLD)

## Dataset Boundary

BrainMetShare files, patient-level materials, restricted outputs, and
permission-dependent artifacts are NOT distributed in this archive.

The following are excluded: all medical images and masks, patient identifiers
(Mets_001–Mets_105), model checkpoints (.pt/.pth/.ckpt), aggregated BrainMetShare
metrics currently under review, and any material whose redistribution status
requires explicit author permission.

## Scope and Limitations

This archive preserves independently authored research directions as a coherent
portfolio. Some projects are synthetic or exploratory; some are mathematical
frameworks; some are implemented experiment pipelines. Readers should distinguish
between demonstrated behavior, verified results, and hypotheses or exploratory
findings yet to be established experimentally.

Some previously included components (e.g., `skiplab/features.py`, `skiplab/metrics.py`)
are omitted because their data interface is tightly coupled to the restricted
BrainMetShare dataset format. This does not reflect on the scientific validity
of the algorithms, which are mathematically generic.

## Citation

```bibtex
@software{youssef_magdy_research_archive,
  author = {Youssef Magdy},
  title = {Research Archive},
  url = {https://github.com/YMA0G0/research-archive},
  year = {2026},
  note = {Curated independent research archive; see README.md for each subproject}
}
```

Link to `CITATION.cff` for additional metadata.

## License

This repository is publicly accessible. No explicit open-source license is currently
granted. Public availability must not be interpreted as public-domain status or
automatic permission to reuse the material. Third-party components retain their
applicable licenses. Existing copyright notices and attribution must be preserved.

Do not label this repository as MIT, Apache, GPL, or another open-source license.

See `LICENSE_STATUS.md` for the full statement.