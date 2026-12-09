# Controlled Standard Raw CNN B6 (ReferenceUNet), 5 Seeds, Soft Dice — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: exploratory restricted-data benchmark; protocol-matched 5 seeds; descriptive paired checks; mixed results; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Does a controlled protocol-matched comparison against a genuine standard raw-input 2D U-Net baseline (B6 `ReferenceUNet`, no wavelet front-end, no gain) establish WSG B4 superiority under exploratory soft-Dice conditions? What measured + withheld results, collapse, mixed recall + Dice patterns, confounds, and unshown claims remain? Conservative status remains `INCONCLUSIVE`, not confirmatory.

## Method (what was actually implemented, with code paths)
- B6 `ReferenceUNet` raw input → U-Net backbone `base_width=4`, `depth=2`; no wavelet front-end; no gain; param count verified; `synthetic_exp_clean/wsg/src/wsg/baselines.py`, `unet.py`.
- B4 `WSGModel` fixed wavelet + WSG-F + spatial per-scale bounded gains + U-Net; B1 `WSGFixed`; B2 `WSGGlobalGain`; B3 `CNNFrontEndModel`; param counts `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`.
- Protocol `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`; B6 report `reports/11/B6_BENCHMARK_REPORT.md`, `B6_BENCHMARK_REPORT.tex`; run id `EXP-CNN-UNET-8EP`.
- Run output `reports/11/EXP-CNN-UNET-8EP.json`; full-VAL `FULLVAL_CNN_UNET.json`; analysis `BENCHMARK_ANALYSIS.json`; checkpoint output directory referenced but not copied.
- Conditions recorded: full restricted TRAIN63/VAL21; same protocol fields; per-slice z-score; soft Dice +1 smoothing; Adam; wd; batch; shuffle; epochs; final checkpoint; sigmoid; matching IoU; matching algorithm; metric; lesion-only slices; seeds; checksums; no test; no restricted outputs reproduced. `numeric_frozen` false; `no_significance_claim` true.
- Training `scripts/run_full_population_experiment.py`; loss `src/wsg/train.py::_loss_fn(loss="dice")`; evaluation `src/wsg/evaluate.py`, `metrics.py`, `metrics_agg.py`, `bootstrap.py`; full-VAL `scripts/evaluate_full_val_checkpoints.py`.
- Analyses recorded: per-seed; aggregate population SD not CI; paired patient-cluster bootstrap descriptive; diameter bins `[0,2,4,8,12,16,inf)`; per-patient variability; FP/slice + FP/patient; FP handling; cache equivalence; no test.
- Streaming / memory implementation detail recorded if present; cached masks `uint8` + converted on read; values unchanged; no restricted output reproduction.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/11/B6_BENCHMARK_REPORT.md` | Main calibrated B6 + B4 report; per-seed; aggregate; paired checks; diameter; patient variability; confounds; limits | Implemented + recorded analysis |
| `reports/11/B6_BENCHMARK_REPORT.tex`, `figures/`, `make_b6_figures.py` | LaTeX + restricted-derived figure sources; not reproduced | Implemented report pipeline |
| `reports/11/EXP-CNN-UNET-8EP.json` | Full experiment record; protocol + outputs + checksums + provenance; results withheld | Executed restricted runs |
| `reports/11/FULLVAL_CNN_UNET.json` | Full-VAL outputs + lesion-size + per-patient details; results withheld | Executed inference + analysis |
| `reports/11/BENCHMARK_ANALYSIS.json` | Aggregate + diameter + paired bootstrap + per-patient; results withheld | Executed analysis |
| `reports/8/CONTROLLED_PROTOCOL.md` | Shared controlled protocol + unavoidable differences + no test + no confirmatory | Implemented protocol |
| `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `AUDIT_METRICS.json` | Architecture verification; B6 vs B1/B2/B4; no standard CNN previously; param counts; measured vs hypothesized | Implemented + executed audit |
| `reports/12`, `reports/8`, `reports/7`, `outputs/`, `checkpoints/`, `predictions/` | Other contrasting runs + restricted outputs; not reproduced | Separate evidence; not re-run |
| `src/wsg/baselines.py`, `unet.py`, `train.py`, `evaluate.py`, `metrics*.py`, `bootstrap.py`, `scripts/` | Code + verification paths | Implemented + tested synthetic checks |

## Findings (numbered, numbers copied exactly, each with a source)
1. B6 supplies a genuine standard raw-input 2D U-Net under the controlled exploratory soft-Dice protocol; before this run the repo audit says no genuine standard CNN baseline existed under Dice. B6 params + B4 params + B1/B2/B3 counts are verified. (source: `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`, `reports/11/B6_BENCHMARK_REPORT.md`, `src/wsg/baselines.py`, `unet.py`)
2. `EXP-CNN-UNET-8EP` completed 5 paired seeds; one learning-pattern detail recorded in repo is reported qualitatively; per-seed numeric results are results withheld. Any numeric claim from restricted artifacts is not reproduced. (source: `reports/11/EXP-CNN-UNET-8EP.json`, `reports/11/B6_BENCHMARK_REPORT.md`, run id `EXP-CNN-UNET-8EP`)
3. B4-vs-B6 results are calibrated as mixed, not blanket superiority. Source reports B4 advantage on Dice/precision/F1/FP-style metrics in recorded aggregate, but B4 does not consistently exceed B6 on lesion recall; results are withheld. (source: `reports/11/B6_BENCHMARK_REPORT.md`, `BENCHMARK_ANALYSIS.json`, `reports/10`)
4. B6 collapse sensitivity is explicitly reported; a collapsed seed cannot be hidden; excluding collapsed seed produces a separate descriptive reading; cause (optimization, budget, architecture, initialization) is not proven. Results withheld. (source: `reports/11/B6_BENCHMARK_REPORT.md`, `BENCHMARK_ANALYSIS.json`, `reports/12/EXP-RF-LRF-20EP_REPORT.md`)
5. Lesion-size detection + FP + patient + full-VAL analyses are implemented + recorded; `[0,2)` / small-lesion bin remains poorly detected in source but numeric results are withheld; no XS/S/M/L; no 3D; no FROC; no FP-scan confirmatory claim. (source: `reports/11/FULLVAL_CNN_UNET.json`, `BENCHMARK_ANALYSIS.json`, `reports/11/B6_BENCHMARK_REPORT.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`)
6. Paired patient-cluster checks are descriptive, not confirmatory; no pre-specified test/alpha/margin; `no_significance_claim`; numeric not frozen; `matching_iou` + prob threshold UNFROZEN in exploratory protocol unless source separately records protocol-only freeze. (source: `reports/11/B6_BENCHMARK_REPORT.md`, `EXP-CNN-UNET-8EP.json`, `reports/5/PROTOCOL_FREEZE.md`, `reports/8/CONTROLLED_PROTOCOL.md`)
7. Confounds remain: B4 vs B6 differences include gain params, wavelet vs raw input, fixed WSG-F preprocessing, same U-Net capacity but different total params, optimization trajectory, 8-epoch budget, collapse; no capacity-matched ablation; no B3; no test. (source: `reports/11/B6_BENCHMARK_REPORT.md`, `reports/10`, `reports/BLOCKERS.md`, `reports/12/EXP-RF-LRF-20EP_REPORT.md`)
8. Conservative choice if source language is stronger than status allows: keep `INCONCLUSIVE`; do not infer `NEGATIVE` for raw CNN, because B6 collapse + mixed recall + no causal isolation means raw U-Net is not disproven; do not infer `DISCOVERY` confirmatory because no test + no significance + confounds. (source: `reports/11/B6_BENCHMARK_REPORT.md`, `reports/1/CORRECTION_CLAIM_LADDER.md`, `reports/BLOCKERS.md`)

## Conclusion (one paragraph justifying the status)
B6 provides an important protocol-matched exploratory baseline, but the recorded evidence does not establish confirmatory WSG vs standard-CNN superiority. B4-vs-B6 results on pooled/patient-macro Dice, precision/F1/FP, lesion-size, recall, and full-VAL style measures are mixed; B4's recall is not consistently higher; B6 can match or exceed recall in learning seeds but with worse FP/Dice in recorded analysis; B6 has collapse sensitivity. Results are **withheld**, no restricted numbers are reproduced. Conservative closure is **INCONCLUSIVE**, not `DISCOVERY`, `NEGATIVE`, or `NO-GO`; no clinical or confirmatory claim.

## Limits (what this does NOT show)
- Results withheld; no restricted numbers, per-patient tables, lesion counts, run outputs, checkpoints, restricted-derived figures, images, masks, patient ids, or patient-level details.
- No confirmatory significance; no alpha; no pre-specified test; no frozen numeric + matching + threshold + margin; no TEST; no clinical validity.
- No 3D lesion / FROC / AP / FP-scan; no XS/S/M/L; no scanner/population/modality external validation; no generalization beyond recorded exploratory protocol.
- No proof raw CNN cannot work with longer budget, different optimization, augmentation, initialization, capacity matching, or confirmatory tuning; B6 collapse not proof raw U-Nets cannot work.
- No architecture causality; no param-matched ablation; no B3; no B5/B7 contrast in B6 line.
- No re-run; no new numbers; no editing restricted artifacts.

## Sources
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.md`
- `synthetic_exp_clean/wsg/reports/11/B6_BENCHMARK_REPORT.tex`
- `synthetic_exp_clean/wsg/reports/11/EXP-CNN-UNET-8EP.json`
- `synthetic_exp_clean/wsg/reports/11/FULLVAL_CNN_UNET.json`
- `synthetic_exp_clean/wsg/reports/11/BENCHMARK_ANALYSIS.json`
- `synthetic_exp_clean/wsg/reports/11/make_b6_figures.py`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_METRICS.json`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/1/NUMERICAL_FIELDS_REQUIRED.md`
- `synthetic_exp_clean/wsg/reports/5/PROTOCOL_FREEZE.md`
- `synthetic_exp_clean/wsg/reports/12/EXP-RF-LRF-20EP_REPORT.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/unet.py`
- `synthetic_exp_clean/wsg/src/wsg/train.py`
- `synthetic_exp_clean/wsg/src/wsg/evaluate.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics.py`
- `synthetic_exp_clean/wsg/src/wsg/metrics_agg.py`
- `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`
- `synthetic_exp_clean/wsg/scripts/evaluate_full_val_checkpoints.py`
- Run id `EXP-CNN-UNET-8EP`
- Checkpoint output `synthetic_exp_clean/wsg/outputs/ckpt_expcnnunet8ep/` (referenced; not copied)
