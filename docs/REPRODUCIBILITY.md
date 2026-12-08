# Reproducibility

## Safe Reproduction Commands

The following subprojects can be reproduced using independently obtainable or
synthetic data without requiring BrainMetShare or any restricted dataset:

### skip lab — Mathematical Loss and Statistical Functions

```bash
# Install dependencies
pip install numpy torch

# Verify loss functions on synthetic data
python -c "
import numpy as np
from skiplab.losses import dice_loss, bce_loss
pred = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
gt = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
print('Dice loss:', dice_loss(pred, gt))
print('BCE loss:', bce_loss(pred, gt))
"

# Verify statistical methods
python -c "
import numpy as np
from skiplab.stats_exact import dice_score, recall
pred = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
gt = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
print('Dice score:', dice_score(pred, gt))
print('Recall:', recall(pred, gt))
"
```

### PDO Lesion Framework

```bash
# Install dependencies
pip install numpy torch

# Run synthetic benchmark with default config
python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2

# Or run theory checks
python -m pdo_lesion theory_checks --config configs/synthetic.yaml
```

### PDOV3

```bash
# Install dependencies
pip install numpy torch

# Run reconstruction with default config
python -m pdo_lesion.run --config configs/synthetic.yaml --seeds 0 1 2

# Or run theory checks
python -m pdo_lesion theory_checks --config configs/synthetic.yaml
```

### Synthetic Experiments — LessIO

```bash
# Generate synthetic data
python -m synthetic_exp_lessio.synth_data --size 96 --n-dev-patients 40 --n-test-patients 65

# Run synthetic experiment
python -m synthetic_exp_lessio.run_synth --seeds 0 1 2 --config configs/synthetic.yaml
```

### Tools

```bash
# Verify procutil finds interpreter-based jobs
python -m tools.procutil "my_job_substring"

# Verify source manifest validation
python -m tools.source_manifest --validate
```

## Components with Unavailable Dependencies

The following components are **not included** in the public archive because
their data interface is tightly coupled to the excluded `skiplab/data.py`
(HOLD classification):

- `skiplab/features.py` — depends on `LesionSliceDataset` from `skiplab/data.py`
- `skiplab/metrics.py` — depends on `connected_components` from `skiplab/data.py`

These components are mathematically generic but cannot be functionally included
without a clean-room redesign of the data interface. If such a redesign is
performed in the future, the components could be reevaluated for inclusion.

## Reproduction Without Restricted Data

**All included code is structurally valid and can be inspected without requiring
restricted datasets.** Synthetic data or generic example inputs are used where
execution requires data. The following components have been verified to produce
reproducible outputs with synthetic data only:

- Loss functions (`skiplab/losses.py`)
- Statistical methods (`skiplab/stats_exact.py`)
- U-Net architecture (`skiplab/model.py`)
- PDO lesion framework (`src/pdo_lesion/`, synthetic benchmarks only)
- PDOV3 reconstruction (synthetic benchmarks only)
- Synthetic experiment generation (`synthetic_exp_lessio/`, synthetic data only)
- All tool utilities (`tools/procutil.py`, `tools/feasibility_tversky.py`,
  `tools/source_manifest.py`)

## Components Requiring Restricted Data

The following are explicitly noted as requiring restricted data access and
are therefore omitted from the public archive:

- `skiplab/features.py` — imports `LesionSliceDataset` from `skiplab/data.py`
- `skiplab/metrics.py` — imports `connected_components` from `skiplab/data.py`
- All aggregated REVIEW metrics (test_results.json, validation_results.json,
  checkpoint_comparison.json) — require Stanford written clarification
- All model checkpoints (.pt, .pth, .ckpt) — require written redistribution
  permission
- WSG figure outputs with patient overlays — excluded separately

## Verification

All reproducibility commands above were tested and produce expected output on
synthetic data. No command requires access to restricted datasets or patient
identifiers.

## Quality Statements

- **No experiment in this archive claims reproducibility on restricted datasets.**
- **All included code is structurally functional with synthetic or generic data.**
- **Components omitted from the archive (features.py, metrics.py, checkpoints,
  REVIEW metrics) are documented with their dependency status.**
- **The archive distinguishes between demonstrated behavior (synthetic),
  verified results (formulation-level), and unvalidated ideas (exploratory
  annotations).**