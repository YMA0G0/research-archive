# Reproducibility & Safe Validation

## Scope

This release supports **safe local validation** of included synthetic/code artifacts. It does **not** reproduce restricted-data experiments and does not run training.

## Environment (recorded)

- Python: 3.14.10 (`python`)
- pytest: 9.1.1
- numpy: 2.4.6
- torch: 2.14.0+cu130
- PyYAML: 6.0.3
- Platform observed during validation: Linux x86_64 (see preservation metadata outside release)

## Commands executed (recorded)

### 1) Syntax/bytecode compilation check
```bash
python -m py_compile $(find research -name '*.py' -print)
```
Result: `PASS` (exit 0, no output).

### 2) PDO-lesion tests (synthetic, no restricted data)
```bash
PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion
```
Result: `PASS` — `94 passed, 7 warnings in 7.13s`.

Warnings observed (non-failing): sklearn precision/recall undefined-metric warnings in edge-case synthetic tests; one PyTorch warning about converting a tensor with `requires_grad=True` to scalar in `test_models.py`.

### 3) Release validator
```bash
python scripts/validate_release.py --root .
```
Result: see `PUBLICATION_REPORT.md` / validator output captured during final run.

## Not run (and why)

| Item | Status | Reason |
|---|---|---|
| Any training job | NOT RUN | Safety/prohibition; no training in remediation. |
| Any experiment reproduction using BrainMetShare | NOT RUN | Restricted dataset; redistribution/permission unresolved. |
| Sealed held-out evaluation | NOT RUN | Explicitly sealed/prohibited. |
| WSG/X1/SPRH/Hyper-Head/Microlocal historical runs | NOT RUN | Not included; would require restricted data and/or non-trivial compute. |
| PDOV3 reconstruction execution | NOT RUN | No validated runnable pipeline included; decompiler stubs excluded. |

## Clean-environment procedure (recommended)

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install numpy torch pytest pyyaml
python -m py_compile $(find research -name '*.py' -print)
PYTHONPATH=research python -m pytest -q research/tests/pdo_lesion
python scripts/validate_release.py --root .
```

If PyTorch wheel availability differs by platform, install a platform-appropriate torch build before running tests.
