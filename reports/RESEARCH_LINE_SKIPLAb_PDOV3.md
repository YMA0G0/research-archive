# Research Lines: Skiplab Utilities (Subset) and PDOV3 (Documentary Subset)

## Skiplab subset

### Question
Provide reusable loss/model/stat utility primitives for related experiments.

### Included
`research/skiplab/losses.py`, `model.py`, `stats_exact.py`, `README.md`.

### Status
Implemented; limited verification (compiled/import-safe in syntax check context not fully exercised beyond py_compile). No restricted-data modules included.

### Limitations
No end-to-end benchmark claims; excluded `features.py`, `metrics.py`, `data.py`.

## PDOV3 documentary subset

### Question
Document historical PDO/PDOV3 reconstruction design and traceability.

### Included
`README.md`, `README_PROMPT_PACK.md`, `pyproject.toml`, and `docs/*.md`.

### Excluded
`reconstruct_disassembly.py` and `reconstruct_engine.py` (pyc/disassembly utilities with internal hardcoded paths; non-reproducible and not required).

### Status
Historical/documentary only. No runnable validated reconstruction pipeline released.

### Limitations
Documentation may describe historical workflows that are not executable from this package.
