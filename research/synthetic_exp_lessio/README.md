# Synthetic Experiments — LessIO

## Scientific Motivation

This archive preserves the LessIO (Legacy Line) research direction as an
archived exploratory line. The work originated on BrainMetShare (105 patients,
15,750 slices, 256×256) but v2 of the redesign was explicitly classified NO-GO.

The scientific motivation centers on intensity-conditioned symbol operators and
their potential for lesion-decodable feature extraction. However, the v1
implementation was never completed — the intensity-conditioned symbol operator
was never implemented, and the v2 redesign was frozen at NO-GO.

## What Is Genuinely Synthetic

All code and data in this archive that involve the `synthetic_exp_lessio/`
directory use independently generated synthetic data. The configuration
(`configs/synthetic.yaml` parameters applied through `config.json`) controls
synthetic data generation with no reference to restricted patient data after
path sanitization (`<REDACTED_ORIGINAL_DATASET_PATH>` → `<DATASET_ROOT>`,
`<redacted-user-home>` → `<redacted-user-home>`).

The following are genuinely synthetic:
- Synthetic data generation scripts (`synth_data.py`, `synth_results.json`)
- Synthetic experiment runs and results (`run_synth.py`, `diag_*.py`)
- Configuration and protocol documents (protocol versions, decision logs)
- Theoretical analyses and GO/NO-GO rulings

## Mathematical or Signal-Processing Questions

The LessIO line addresses questions about intensity-conditioned symbol
operations on biomedical image data. The key scripts preserved here explore:

- **Intensity conditioning**: How symbol gain varies with local image intensity
- **Subregion analysis**: How local subregions of interest affect symbol emergence
- **Pairwise distributions**: How symbol statistics distribute across patient
  cohorts (v1 used <REDACTED_PATIENT_ID_RANGE>; v2 explicitly NO-GO)
- **Failure analysis**: Why certain operator configurations collapse (BCE collapse,
  B5/OOM collapse, seed sensitivity)

## Role of Each Included Experiment Script

| Script | Purpose | Synthetic? |
|--------|---------|-----------|
| `synth_data.py` | Generate synthetic data with controllable properties | Yes |
| `run_synth.py` | Run synthetic experiments across seeds and configs | Yes |
| `diag_real_piA_sanity.py` | Sanity check: verify data directory paths | No (paths sanitized) |
| `diag_signal_source.py` | Signal source diagnostics | No (paths sanitized) |
| `diag_local_2d_frequency.py` | Local 2D frequency analysis | No (paths sanitized) |
| `diag_score_audit.py` | Audit: score stability across runs | No (paths sanitized) |
| `diagnose_part0.py` | Part 0 diagnostic from v1 framework | No (historical) |
| `learned_symbol.py` | Learned symbol analysis (v1) | No (historical) |
| `test_learned_symbol.py` | Tests for learned symbol analysis | No (historical) |
| `run_part0.py` | Run v1 part 0 experiment | No (historical) |
| `stage3_assembly.py` | Stage 3 assembly from v1 framework | No (historical) |
| `stage3_smoke.py` | Smoke test for stage 3 | No (historical) |
| `test_diag_intensity_subregions.py` | Test: intensity subregion diagnostics | No (historical) |
| `test_diag_pairwise_distribution.py` | Test: pairwise distribution diagnostics | No (historical) |
| `INTEGRATION_SUMMARY.md` | Summary of integration findings | No (historical) |
| `GO_NO_GO.md` | GO/NO-GO ruling document | No (historical) |
| `DECISION_LOG.md` | Decision log for v1/v2 status | No (historical) |
| `PROTOCOL_V2_RECONCILED_20261126.md` | v2 reconciliation protocol | No (historical) |
| `V2_STAGE0_SPEC.md` | v2 stage 0 specification (NO-GO) | No (historical) |
| `IMPLEMENTATION_CHECKLIST.md` | Implementation checklist | No (historical) |
| `INTEGRATION_SUMMARY.md` | Integration summary | No (historical) |
| `DESIGN.md` | Design documentation | No (historical) |
| `RESEARCH_RECORD.md` | Research record | No (historical) |
| `DESIGN.md` | Design documentation | No (historical) |
| `synth_results.json` | Synthetic experiment results | Yes |
| `synthetic_part0.py` | v1 synthetic part 0 | No (historical) |
| `old_attempt/diag_learned_symbol.py` | Old attempt at learned symbol | No (historical) |
| `old_attempt/learned_symbol.py` | Old learned symbol script | No (historical) |
| `old_attempt/test_learned_symbol.py` | Old test for learned symbol | No (historical) |

## Limitations and Historical Status

- **v1**: Exploratory research on BrainMetShare data. The intensity-conditioned
  symbol operator was **never implemented** — v1 is exploratory/partial, not a
  completed confirmatory study. 31 tests passed, 579,956-pair matched set
  generated, but the central operator was missing.

- **v2**: Explicitly NO-GO. Decision: "NO-GO for implementation … DESIGN PHASE —
  Implementation NOT authorized." GO_NO_GO: "NO-GO for implementation of the
  intensity-conditioned symbol operator. DESIGN PHASE — do not authorize any
  experiment." The v2 stage 0 spec proposes designs but does not authorize
  experimentation.

- **This archive**: Includes only the historical documentation and synthetic
  experiment scripts. No real BrainMetShare data is included. No v2 experiments
  are included. The synthetic data generation scripts (`synth_data.py`,
  `run_synth.py`) are included as genuinely synthetic components.

## Relationship to Other Projects

- **PDO lesion framework** (`src/pdo_lesion/`): Independent; no code dependency.
- **PDOV3** (`PDOV3/`): Independent reconstruction engine; no code dependency.
- **Tools** (`tools/`): No code dependency.
- **skiplab**: Historical precursor; no code dependency.

## Reproducibility

```bash
# Generate synthetic data
python -m synthetic_exp_lessio.synth_data --size 96 --n-dev-patients 40 --n-test-patients 65

# Run synthetic experiment
python -m synthetic_exp_lessio.run_synth --seeds 0 1 2 --config configs/synthetic.yaml

# Or run a single diagnostic
python -m synthetic_exp_lessio.diag_signal_source --config config.json
```

Note: All synthetic data generation uses independently controlled random seeds
and does not require restricted datasets. Path references in config files have
been sanitized (`<DATASET_ROOT>`, `<redacted-user-home>`) and do not point to real patient
data.