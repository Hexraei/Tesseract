# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| option_aliases | option_behavior | pass | pass | pass | 5/5 | pass | pass | not run | not run |
| regex_param_type | parameter_type | pass | pass | pass | 11/12 | pass | pass | not run | not run |
| completion_item_description | shell_completion | pass | pass | pass | 8/8 | pass | pass | not run | not run |
| clirunner_mixin_stdin | testing_utils | pass | pass | FAIL | 4/4 | pass | pass | not run | not run |
| help_show_defaults | help_formatting | pass | pass | pass | 10/12 | pass | pass | not run | not run |

Variation: min pair distance 0.895, mean 0.971, 5 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- prompt_timeout: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/termui.py (matched 0)
The first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:
--- exact text 
