# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| completion_item_hidden | shell_completion | pass | pass | pass | 7/7 | pass | pass | not run | not run |

Variation: min pair distance None, mean None, 1 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- custom_help_sections: no candidate passed the checks: need at least 3 feature tests, collected 0 after the change.

- mutually_exclusive_option_groups: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2)
- option_value_transformer: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2)
