# Scientific Limitations and Non-Claims

## Global limitations

1. **No clinical validation.** Nothing in this archive is clinically validated.
2. **No restricted-data release.** BrainMetShare-derived images, masks, labels, predictions, checkpoints, and patient-level outputs are excluded.
3. **No permission clearance.** Stanford AIMI/BrainMetShare redistribution permission remains unresolved for dataset-derived materials.
4. **No training reproduction.** No training was run during remediation.
5. **Historical evidence is partial.** Some source run artifacts exist outside this package, but many claims were not independently reproducible from public artifacts.

## Claim calibration rules used

- Software test pass != scientific validity.
- Executed script/run artifact != validated result.
- Synthetic-pilot evidence != real-world generalization.
- Code-level mechanism evidence != historical outcome unless the outcome artifact is directly observed.

## Line-specific limitations

### PDO-lesion
- Evidence supports code integrity for tested synthetic cases (94 pytest tests passed).
- No real MRI evaluation, no clinical endpoint, no external cohort.

### Skiplab subset
- Utility code only; excluded data-coupled modules (`features.py`, `metrics.py`, `data.py`).

### PDOV3
- Documentary subset only. No runnable/validated reconstruction pipeline is released.

### LessIO
- GO-NO/NO-GO design decision documented in source; synthetic scripts/results exist in source but not packaged as validated evidence.

### WSG
- Source contains execution artifacts, but they are not publicly included and were not independently validated end-to-end. Prior claim "no experiments executed" was inaccurate.

### X1
- Stage A execution evidenced; Stage B smoke failure evidenced; later-stage completion not evidenced.

### SPRH
- Preregistration/decision blockers evidenced; control/probe mechanism concerns evidenced in code; historical outcomes not rerun.

### Hyper-Head
- Phase-0 code-level gate defects evidenced; historical numeric outcomes not reproduced.

### Microlocal
- Mixed evidence in source; excluded from public package due to provenance/permission/curation risk.
