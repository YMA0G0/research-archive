# PDO Research — Prompt Pack

A staged implementation pack for smaller/quota-limited coding models. Use one prompt per stage, stop at every gate, and require a handoff before changing sessions.

## Setup
1. Copy the original user specification verbatim into `docs/AUTHORITATIVE_SPEC.md`. Do not paraphrase it.
2. Start with `prompts/P00_BOOTSTRAP.md`.
3. Run stages P01–P09 in order. Do not skip review gates.
4. After each stage, use `prompts/REVIEW_PROMPTS.md` and update `docs/HANDOFF.md`.

## Stage map
| Prompt | Scope |
|---|---|
| P00 | Bootstrap, specification lock, traceability |
| P01 | Operators, unit tests, theory checks |
| P02 | Synthetic dataset and fig01 |
| P03 | Models M0–M6 |
| P04 | Training engine |
| P05 | Evaluation engine |
| P06 | CPU quick end-to-end smoke |
| P07 | Full benchmark and capacity sweep |
| P08 | Analyses A–F and trained-gain wavelet probe |
| P09 | Figures 01–12, summary, reproducibility audit |

## Rules
A file existing is not evidence it works. A function existing is not evidence it ran. Passing unit tests is not proof of scientific validity. Quick-smoke metrics are not scientific results. Every result must map to a run ID, config, seed, split, checkpoint, command, and output.
