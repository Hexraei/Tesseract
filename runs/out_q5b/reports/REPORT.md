# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| format_file_size | parameter_type | pass | pass | pass | 12/12 | pass | pass | not run | not run |
| progressbar_show_elapsed | termui_feature | pass | pass | FAIL | 6/12 | pass | pass | not run | not run |

Variation: min pair distance 0.985, mean 0.985, 2 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- contextualize: no candidate passed the checks: response missing edits or test file
