# Controlled Soft-Dice B1/B2/B4, 2 Paired Seeds — Closure Report

- Closure status: INCONCLUSIVE
- Evidence level: exploratory restricted-data comparison; 2 paired seeds; mixed patient-level + influential-patient sensitivity; no confirmatory; results withheld
- Data class: restricted-withheld

## Question (2–3 sentences)
Under a controlled exploratory soft-Dice protocol, do WSG B4 gains outperform B1 fixed and B2 global-gain baselines on restricted BrainMetShare TRAIN/VAL? What remains unshown because only 2 paired seeds completed, results are restricted, patient-level effects are mixed, influential-patient sensitivity exists, TEST is sealed, and confirmatory requirements are not met? 

## Method (what was actually implemented, with code paths)
- Protocol `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`; original 2-seed report `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`; source runs `EXP-DICE-8EP`, `EXP-DICE-8EP-S345`, `EXP-DICE-8EP_partial`, `EXP-DICE-8EP-S345_partial`, `EXP-DICE-8EP` in `reports/7/`; outputs checkpoint dirs are not copied.
- Models `B1 WSGFixed`, `B2 WSGGlobalGain`, `B4 WSGModel`; `B4` spatial gains; `B2` spatially constant per-scale gains; `B1` `γ≡1`. Shared WSG-F fixed wavelet preprocessing + padding + boundary + `sbar`; B4 only differs in gain mechanism among B1/B2/B4. Code `synthetic_exp_clean/wsg/src/wsg/baselines.py`, `layer_torch.py`, `gain.py`, `metrics.py`, `metrics_agg.py`, `bootstrap.py`, `train.py`, `evaluate.py`.
- Runner `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`; analysis `analyze_controlled_dice.py`, `analyze_full_population.py`, `diagnose_dice_checkpoints.py`, `evaluate_full_val_checkpoints.py`.
- Conditions held constant: full TRAIN63/VAL21 restricted population, no silent exclusions; split + `sbar` checksums referenced; per-slice z-score; lesion label; soft Dice +1 smoothing; Adam; no schedule; no early stopping; batch; shuffle; epochs; final checkpoint; sigmoid; matching IoU; matching algorithm; metric; no augmentation. Numeric/protocol fields noted UNFROZEN; no confirmatory claim.
- Patient-level paired bootstrap / cluster analysis in `ANALYSIS_CONTROLLED_DICE.json`, `ANALYSIS_FULL_POPULATION.json`, `FULLVAL_DICE_8EP.json`, `DIAGNOSTICS_DICE.json`, `DIAGNOSTICS_DICE_S345.json`, `FULLVAL_DICE_S345.json`, `reports/9/wsg_report_20261127/README.md`.
- Additional context `reports/10`, `reports/11`, `reports/12` cited only for contrast, not to upgrade this 2-seed line.

## Evidence inspected (table: artifact | what it shows | executed/implemented)
| artifact | what it shows | executed/implemented |
|---|---|---|
| `reports/8/FINAL_REPORT_CONTROLLED_DICE.md` | Calibrated 2-seed conclusion; mixed + hypothesis-generating; limitations; influential-patient; results withheld | Executed + recorded analysis |
| `reports/8/CONTROLLED_PROTOCOL.md` | Controlled protocol + unavoidable differences + honesty checklist | Implemented protocol |
| `reports/8/ANALYSIS_CONTROLLED_DICE.json`, `ANALYSIS_CONTROLLED_DICE_5SEED.json` | Analysis outputs; 2-seed source + separate 5-seed context; results withheld | Executed analysis |
| `reports/8/DIAGNOSTICS_DICE.json`, `DIAGNOSTICS_DICE_S345.json` | Mechanistic diagnostic outputs; results withheld | Executed diagnostics |
| `reports/8/FULLVAL_DICE_S345.json`, `reports/7/FULLVAL_DICE_8EP.json` | Full-VAL FP + lesion-size bins; results withheld | Executed inference + analysis |
| `reports/7/EXP-DICE-8EP.json`, `EXP-DICE-8EP_partial.json`, `EXP-DICE-8EP-S345*` | Source restricted run records; results withheld | Executed restricted runs |
| `reports/7/ANALYSIS_FULL_POPULATION.json`, `FINAL_REPORT.md` | Full-population synthesis + cautions; results withheld | Executed analysis |
| `reports/9/wsg_report_20261127/README.md`, `main.pdf` | Report packaging + provenance + figure checklist + calibrated result summary; no restricted-derived figures reproduced | Implemented report |
| `reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md` | Protocol consistency + architecture + no standard CNN + contrast | Implemented audit |
| `src/wsg/`, `scripts/` | Implementation + analysis scripts | Implemented |

## Findings (numbered, numbers copied exactly, each with a source)
1. The source report's calibrated verdict is hypothesis-generating / not confirmatory; it does not claim confirmatory superiority, clinical benefit, TEST evidence, or uniform patient-level + lesion-size advantage. (source: `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/9/wsg_report_20261127/README.md`)
2. Findings that require restricted dataset-derived numeric values are **results withheld**; no numeric metric, per-patient result, lesion-size bin count, restricted table/figure, checkpoint, run output, patient id, or image/mask is reproduced. (source: `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `DIAGNOSTICS_DICE.json`, `FULLVAL_DICE_8EP.json`, `EXP-DICE-8EP.json`)
3. On pooled VAL lesion-only metrics recorded in repo, B4 shows narrow supportive findings vs B1 on Dice in this exploratory arm; vs B2 patient-level results are mixed + seed-dependent; any numeric result is results withheld. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/7/FINAL_REPORT.md`, `ANALYSIS_FULL_POPULATION.json`)
4. Patient-level checks are explicitly reported as mixed; influential-patient sensitivity (one high-lesion-burden patient) can affect pooled recall; excluding influential patients changes conclusions in some seeds; aggregate metrics hide total-failure patients; pooled vs patient-macro can disagree. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/7/FINAL_REPORT.md`, `reports/9/wsg_report_20261127/README.md`)
5. Only 2 valid paired seeds; 3 extra seeds attempted but not completed due recorded wall-time; 5-seed target infeasible under measured budget in this line; no significance testing / pre-registered α/margin; no confirmatory claim. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/EXPERIMENT_LOG.md`, `reports/BLOCKERS.md`, `reports/8/CONTROLLED_PROTOCOL.md`)
6. Baseline expansion + protocol fields not fully resolved: B5/B3/B6/B7 under Dice not run in this line; B5 already separate 1-seed BCE/other; matching IoU + prob threshold + numeric fields UNFROZEN; Dice+focal not used; 2D not 3D; no FROC/AP; TEST sealed. (source: `reports/8/FINAL_REPORT_CONTROLLED_DICE.md`, `reports/BLOCKERS.md`, `reports/1/NUMERICAL_FIELDS_REQUIRED.md`, `reports/5/PROTOCOL_FREEZE.md`)

## Conclusion (one paragraph justifying the status)
This 2-paired-seed controlled soft-Dice line is **INCONCLUSIVE**. The restricted evidence is supportive for B4 vs B1 on Dice in narrow pooled readings and learned bounded spatially varying scale-specific gains, but patient-level + recall + lesion-size results vs B2 are mixed + seed-dependent; pooled results can be influenced by one patient. Because results are restricted, results are **withheld**, not reproduced numerically. Conservative weaker status applies: `DISCOVERY` would overstate, `NEGATIVE` would overstate; no confirmatory conclusion is possible. No clinical/medical claim; no TEST; no re-run; no new numbers.

## Limits (what this does NOT show)
- Results withheld; no restricted numbers, tables, figures, outputs, checkpoints, ids, images, masks, or patient-level details.
- Only B1/B2/B4 under exploratory soft Dice; 2 paired seeds; no full baseline matrix under Dice; no standard CNN proof in this line.
- No confirmatory pipeline, frozen numeric protocol, alpha/margin, preregistered test, independent confirmatory review, TEST evaluation, or clinical validation.
- No 3D lesion / FROC / AP / FP-scan claims; no XS/S/M/L claims; lesion-size results mixed + restricted.
- No causal claim that WSG spatial gains cause improvement; mechanistic observation + mixed patient-level evidence only.
- No uniform superiority across patients, lesion sizes, seeds, metrics, or baselines.

## Sources
- `synthetic_exp_clean/wsg/reports/8/FINAL_REPORT_CONTROLLED_DICE.md`
- `synthetic_exp_clean/wsg/reports/8/CONTROLLED_PROTOCOL.md`
- `synthetic_exp_clean/wsg/reports/8/ANALYSIS_CONTROLLED_DICE.json`
- `synthetic_exp_clean/wsg/reports/8/ANALYSIS_CONTROLLED_DICE_5SEED.json`
- `synthetic_exp_clean/wsg/reports/8/DIAGNOSTICS_DICE.json`
- `synthetic_exp_clean/wsg/reports/8/DIAGNOSTICS_DICE_S345.json`
- `synthetic_exp_clean/wsg/reports/8/FULLVAL_DICE_S345.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP_partial.json`
- `synthetic_exp_clean/wsg/reports/7/EXP-DICE-8EP-S345.json` if present
- `synthetic_exp_clean/wsg/reports/7/FULLVAL_DICE_8EP.json`
- `synthetic_exp_clean/wsg/reports/7/ANALYSIS_FULL_POPULATION.json`
- `synthetic_exp_clean/wsg/reports/7/FINAL_REPORT.md`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/README.md`
- `synthetic_exp_clean/wsg/reports/9/wsg_report_20261127/main.pdf`
- `synthetic_exp_clean/wsg/reports/10/architecture_eval_audit_20261127/AUDIT_REPORT.md`
- `synthetic_exp_clean/wsg/reports/BLOCKERS.md`
- `synthetic_exp_clean/wsg/reports/EXPERIMENT_LOG.md`
- `synthetic_exp_clean/wsg/reports/PROGRESS.md`
- `synthetic_exp_clean/wsg/src/wsg/baselines.py`
- `synthetic_exp_clean/wsg/src/wsg/layer_torch.py`
- `synthetic_exp_clean/wsg/src/wsg/gain.py`
- `synthetic_exp_clean/wsg/scripts/run_full_population_experiment.py`
- `synthetic_exp_clean/wsg/scripts/analyze_controlled_dice.py`
- Run ids: `EXP-DICE-8EP`, `EXP-DICE-8EP-S345`, `EXP-DICE-8EP_partial`, `EXP-DICE-8EP-S345_partial`
- Commits referenced by repo: `97fc7c2`, `a5a84f4`, `3076abc`, `1e7d74e`, `da1417a`, `5f8fd6b`
