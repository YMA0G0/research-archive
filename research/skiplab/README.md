# skiplab — Mathematical Research Utilities

## Intellectual Motivation

This subpackage provides generic mathematical and statistical utilities for
computational imaging research. The loss functions and exact statistical methods
preserved here are formulated independently of any particular dataset or model
architecture; they operate on abstract prediction and ground-truth representations.

The motivation is to preserve a core set of mathematically rigorous tools that
can be applied to any segmentation task, without requiring access to restricted
patient data or trained model checkpoints.

## Central Research Question

What generic loss and evaluation functions can be defined and computed without
dataset-specific assumptions, and how do they compose with generic neural network
architectures for segmentation research?

## Core Idea

- **Loss functions** (`losses.py`): Implement standard segmentation loss formulations
  (Dice, cross-entropy, BCE) as pure functions operating on numpy/pytorch tensors.
- **Statistical methods** (`stats_exact.py`: Implement exact (non-asymptotic) statistical
  tests for comparing segmentation performance across patient clusters, mechanism
  discrimination, and paired comparisons.

All formulations are expressed in terms of numpy tensors and PyTorch operations
that are dataset-agnostic.

## Core Idea (continued)

The central insight is that segmentation evaluation reduces to a small set of
composable operations: thresholding, connected component analysis, area/dice
computation, and pairwise statistical comparison. These operations do not
intrinsically require patient-level data; their inputs are binary or probabilistic
segmentation masks and associated labels.

## Mathematical or Algorithmic Formulation

### Loss Functions (`losses.py`)

- **Dice loss**: $1 - \frac{2\sum pred \cdot gt}{\sum pred + \sum gt + \epsilon}$
- **Binary cross-entropy**: Standard BCE implementation with logits or probabilities
- **Generalized Dice loss**: Weighted Dice score accounting for class imbalance

### Statistical Methods (`stats_exact.py`)

- **Dice score**: $D = \frac{2|P \cap G|}{|P| + |G|}$ where $P$ is the predicted
  segmentation and $G$ is the ground truth.
- **Recall**: $\frac{TP}{TP + FN}$
- **Precision**: $\frac{TP}{TP + FP}$
- **Average precision**: Integral of precision-recall curve
- **ROC AUC**: Area under the receiver operating characteristic curve

## Implementation Map

| File | Responsibility |
|------|----------------|
| `losses.py` | Loss function implementations (pure functions) |
| `stats_exact.py` | Statistical test implementations |
| `model.py` | U-Net architecture (generic; no restricted-data dependency) |

**Input**: Prediction tensors, ground-truth masks (as numpy arrays or torch tensors)
**Output**: Scalar loss values, test statistics, p-values

## Inputs, Outputs, and Dependencies

- **Dependencies**: numpy, torch (optional; functions can operate on numpy arrays alone)
- **Fully runnable without BrainMetShare**: Yes — all included code is structurally
  functional with synthetic or generic data
- **Omitted**: `features.py` and `metrics.py` are omitted because they import
  from `skiplab/data.py` (HOLD), which is tightly coupled to the BrainMetShare
  dataset format. A clean-room redesign of the data interface would be required
  for inclusion.

## Relationship to Other Projects

- **PDO lesion framework** (`src/pdo_lesion/`): Uses loss functions from `skiplab/`
  as evaluation criteria.
- **PDOV3** (`PDOV3/`): Complementary reconstruction engine; independent.
- **Tools** (`tools/`): `procutil.py` and `feasibility_tversky.py` provide
  auxiliary utilities used across projects.

## Experimental Status and Evidence

- **Theoretical/formulation**: All loss functions and statistical methods are
  mathematically formulated and verified on synthetic data.
- **No peer-reviewed publication claims**: Results are formulation-level, not
  experimental.
- **Synthetic verification**: Loss values and test statistics computed on
  synthetic 64×64 images with known ground truth (config `synthetic.yaml`).

## Limitations and Open Questions

- `features.py` and `metrics.py` are omitted due to dependency on
  `skiplab/data.py`; a clean data interface redesign is needed for inclusion.
- All included code is formulation-level; no experimental comparison with
  real medical data is claimed or supported from this archive.

## Reproducibility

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
```