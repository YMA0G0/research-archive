# pdo_lesion: CNN-generated scale-dependent pseudodifferential operator for small-lesion detection

**Status: P00 bootstrap only. Repository structure and specification traceability established. No scientific code implemented.**

## Overview

This project implements a CNN-generated scale-dependent pseudodifferential operator (PDO) for small-lesion detection in 2D images, as specified in `docs/AUTHORITATIVE_SPEC.md`.

**P00 status**: Repository structure, directory layout, pyproject configuration, and specification traceability have been set up. No operators, data, models, or experiments have been implemented.

## Repository Layout

```
pdo_lesion/
├── configs/           # YAML config files
├── docs/              # Specification and decision logs
├── scripts/           # Runtime scripts
├── tests/             # pytest test suite
├── pyproject.toml     # Python project metadata and tool config
└── src/pdo_lesion/    # Package source
    ├── data/          # Synthetic dataset generation
    ├── models/        # M0-M6 model implementations
    ├── ops/           # Differentiable operators (grid, bands, gain normalization, PDO, wavelets, aggregation)
    ├── analysis/      # CNN-PDO separation analyses A-F
    ├── viz/           # Figure rendering
    └── utils/         # Deterministic seeding, logging, etc.
```

## Quick Start (structure only)

```bash
# Install in development mode (no PyTorch dependency pulled yet)
pip install -e .

# Verify structure
python -c "from pdo_lesion.utils import seed_everything; print('OK')"
```

See `docs/AUTHORITATIVE_SPEC.md` for the full specification. The `SPECIFICATION_TRACEABILITY.md` table maps every numbered requirement to its implementation file.

## P00 Bootstrap

This initial commit establishes:
- Directory structure per AUTHORITATIVE_SPEC §8
- pyproject.toml with Python >=3.10, pytest, ruff, black
- SPECIFICATION_TRACEABILITY.md expanded to all S01-S15 IDs
- DECISIONS.md, EXPERIMENT_LOG.md, HANDOFF.md from templates
- Minimal README without claiming unimplemented functionality

## Development

```bash
# Lint
ruff check src/pdo_lesion/ tests/

# Format
black src/pdo_lesion/ tests/

# Run tests (currently none - P00 scope)
pytest -v
```