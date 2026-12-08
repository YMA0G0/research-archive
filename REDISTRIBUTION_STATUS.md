# Redistribution Status

This document is a factual status record, not legal advice.

## Categories

| Category | Status | Examples / notes |
|---|---|---|
| A. Researcher-authored code/docs with no restricted-data dependency observed | INCLUDED | PDO-lesion source/tests/configs, skiplab subset, tools subset, release docs. |
| B. Third-party material with verified compatible license | NONE IDENTIFIED | No third-party source bundles included. Dependencies are external packages, not vendored. |
| C. Dataset-dependent material with explicit redistribution permission | NONE IDENTIFIED | No written permission artifact included. |
| D. Dataset-dependent material with unresolved permission | HOLD / EXCLUDED | BrainMetShare-derived aggregates/metrics/plots/CIs/checkpoints/logs/run artifacts; any dataset-derived summaries. |
| E. Must remain excluded | EXCLUDED | Patient images/masks/IDs/predictions, sealed held-out data, checkpoints, restricted raw logs. |

## Stanford AIMI / BrainMetShare

- Prior questions were prepared in staging (`STANFORD_AIMI_QUESTIONS.md`) but are not resolved in this package.
- No dataset-derived material is included in this v2 public tree.
- Public release is blocked from claiming legal clearance for dataset-derived artifacts.

## Explicit holds

| Hold item | Why held | Required action |
|---|---|---|
| BrainMetShare-derived aggregate metrics/plots/CIs/summaries | Permission unresolved | Obtain written permission/clarification from Stanford AIMI before any publication. |
| Checkpoints/weights trained on restricted data | Permission unresolved; dataset-derived | Do not publish without explicit written permission. |
| WSG/X1/SPRH/Hyper-Head/Microlocal run artifacts | Mixed provenance + restriction/verification uncertainty | Curate only after permission/provenance review; publish only safe, authorized artifacts. |
| `audit_normalization.py` / feasibility scripts tied to restricted runs | Restricted-data workflow dependency | Redesign against synthetic/public data before considering release. |

## Release consequence

This candidate can be reviewed by researchers for code/docs structure, but **must not be represented as legally cleared for public redistribution of any restricted dataset-derived material**.
