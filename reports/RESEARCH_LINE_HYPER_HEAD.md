# Research Line: Hyper-Head

## 1. Research question
Can hyper-head gating/thresholding/training phases produce reliable lesion-cell recall under the phase-0 protocol?

## 2. Original hypothesis
Not established.

## 3. Mathematical / computational formulation
Phase-0 code computes recall at fixed FP/scan threshold from sorted negative scores.

## 4. Architecture / algorithm
Source `runs/hyper_head/phase0.py` trains/evaluates B0/I1/H_img arms and reports aggregate recall.

## 5. Experimental design
Phase-0 gates and small-arm evaluation; Phase 1 pending per source report.

## 6. Data provenance
Source run depends on project datasets/caches; not included.

## 7. Actual execution status (source evidence)
- `runs/hyper_head/REPORT.md` states "Phase 0 ... ALL PASS" (self-reported) and "Phase 1 status -- PENDING".
- Code-level issues observed in `phase0.py`: threshold selected using evaluated negative scores (`thr` from sorted `neg`), and bootstrap loop samples patient IDs but ignores them (`subset_neg_frac = float(np.mean(recalls))`).

## 8. Results
No independent rerun. Self-reported phase-0 pass is not treated as validated scientific result.

## 9. Negative / inconclusive findings
Metric/validation leakage risk and bootstrap implementation defect are evidenced in code.

## 10. Known limitations
No reproducible public run package; no Phase 1 completion evidence.

## 11. Reproducibility instructions
Not included.

## 12. Current research status
**Incomplete/abandoned; code-level gate defects evidenced.**
