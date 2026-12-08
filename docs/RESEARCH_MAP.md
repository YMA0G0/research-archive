# RESEARCH_MAP.md

## Research Lines

### 1. Skip / Lesion-Decodability (SPRH)
Skip-feature diagnostic using a frozen 2D U-Net on BrainMetShare. Investigates whether lesion-decodable information survives feature-stride compression.

Status: Excluded from release (requires BrainMetShare-trained encoder and patient-specific features).

### 2. Wavelet–Symbol Gain (WSG)
Image-conditioned PDO-style operators. Experiments on synthetic data.

Status: Partially included (code may be generic; figure outputs with patient overlays excluded).

### 3. Loss-Function Experiments
Generic loss implementations on synthetic data.

Status: Included (`research/skiplab/losses.py`).

### 4. Registration / Deformation-Gating
Equivariant / geometric-deep-learning foundations.

Status: Not included in this release.

### 5. PDO Synthetic Pilot
Independent synthetic PDE framework (`src/pdo_lesion/`, `PDOV3/`).

Status: Included.

### 6. Microlocal PDO Feasibility
Localized integral-driven adaptive symbol analysis using real BrainMetShare MRI slices.

Status: Excluded (requires BrainMetShare data).

### 7. LessIO Legacy Line
v1 diagnostics on BrainMetShare (105 patients). v2 redesign explicitly NO-GO.

Status: Included as historical reference (NO-GO design documented; implementation not authorized).

### 8. Literature Review
Review of small brain-metastasis detection/segmentation.

Status: Included (subject to copyright check).

## Topic Categories

| Topic | Description | In Release |
|-------|-------------|------------|
| T01_sprh | SPR research line | No |
| T04_medical_skip_diagnostic | Medical skip-diagnostic | No |
| T06_microlocal_pdo_feasibility | Microlocal PDO | No |
| T09_WSG_clean_line | WSG clean line | Partial |
| T10_microlocal_PDO | Microlocal PDO feasibility | No |
| T11_non_topical_artifacts | Non-topical artifacts | Yes |

---