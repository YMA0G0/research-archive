# pdo-lesion

Synthetic pilot for a spatially parameterized, image-conditioned PDO-style operator for small-lesion detection research.

> Location: this standalone project lives in `pdo-lesion/` at the research-archive root (PR integration). The same 36 preserved source/test/config files also remain at `research/src/pdo_lesion/`, `research/tests/pdo_lesion/`, `research/configs/` in the archive layout; this `pdo-lesion/` copy is the self-contained, `pip install -e ".[test]"`-ready project.

## Research question

Can a spatially parameterized, image-conditioned PDO-style operator be implemented as a testable synthetic lesion-detection model with inspectable math/code behavior?

## What this package implements

`pdo_lesion` is a small Python package extracted as a standalone repository. It implements:

- procedural synthetic 2D lesion/distractor data generation (`pdo_lesion.data.synthetic`);
- radial/log-frequency band construction and PDO operator components (`pdo_lesion.ops.grid`, `pdo_lesion.ops.pdo`, `pdo_lesion.ops.wavelets`, `pdo_lesion.ops.gains`, `pdo_lesion.ops.aggregate`);
- model variants M0-M6 (`pdo_lesion.models`);
- training and evaluation helpers (`pdo_lesion.train`, `pdo_lesion.eval.metrics`);
- theory checks for implemented operator properties (`pdo_lesion.theory_checks`);
- a CLI entry point (`python -m pdo_lesion.run`).

## Mathematical / operator formulation (implemented form)

The implemented operator form (as documented in source code/reports) is:

$$
(\mathcal{P}x)(u)=\mathcal{F}^{-1}\!\left(\sum_{k=1}^{K} g_k(u;\,x)\,\phi_k(\xi)\,\widehat{x}(\xi)\right)(u)
$$

where $\widehat{x}$ is the Fourier transform of the input image, $\phi_k(\xi)$ is a radial/log-frequency profile bank, and $g_k(u;x)$ are spatial gain/conditioning maps. The operator output is aggregated/read out to lesion logits/mask predictions. This is an implemented mathematical/operator form, not a clinical model claim.

## Repository structure

```text
pdo-lesion/
├── README.md
├── LIMITATIONS.md
├── CITATION.cff
├── pyproject.toml
├── .gitignore
├── configs/
│   ├── quick.yaml
│   └── synthetic.yaml
├── src/
│   └── pdo_lesion/
│       ├── __init__.py
│       ├── analysis/
│       ├── data/
│       ├── eval/
│       ├── models/
│       ├── ops/
│       ├── utils/
│       ├── viz/
│       ├── run.py
│       ├── theory_checks.py
│       └── train.py
└── tests/
    └── pdo_lesion/
        ├── conftest.py
        └── test_*.py
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

`pandas` is included in the declared dependencies as an explicitly requested package-management dependency; the kept source imports it in `pdo_lesion.utils.io` (CSV/DataFrame helpers).

## Canonical test command

```bash
python -m pytest -q
```

## Example CLI (synthetic smoke run)

```bash
python -m pdo_lesion.run --config configs/quick.yaml --quick --seeds 0
```

The CLI also accepts a full synthetic config (`configs/synthetic.yaml`) and multiple seeds; runtime/cost depends on environment.

## Current implementation status

- Implemented: package code, synthetic configs, and pytest suite are present.
- Evidence scope: synthetic/software-tested code path only. A prior source-candidate run recorded `94 passed, 7 warnings` in its recorded environment; that is historical source evidence, not a claim that this standalone copy has been verified in the current environment until the verification report is produced.
- Not established by this repository: clinical validity, external generalization, or superiority over established methods.

## Limitations

See [`LIMITATIONS.md`](LIMITATIONS.md).

## License / reuse

No license has been selected. All rights are reserved by default; reuse and redistribution permissions should not be assumed.
