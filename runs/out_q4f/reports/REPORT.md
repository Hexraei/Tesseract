# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| completion_item_descriptions | shell_completion | pass | pass | pass | 6/6 | pass | pass | not run | not run |
| clirunner_isolated_env | testing_utils | pass | pass | FAIL | 2/2 | pass | pass | not run | not run |
| help_width_envvar | help_formatting | pass | pass | pass | 3/4 | pass | pass | not run | not run |

Variation: min pair distance 0.987, mean 0.99, 3 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- option_group_exclusivity: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2)
- ip_address_param_type: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/types.py (matched 0)
The first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:
--- exact text o
- progressbar_format_string: no candidate passed the checks: feature tests fail after the change: tests/test_feature_progressbar_format_string.py::test_progressbar_format_string_attribute_on_instance, tests/test_feature_progressbar_format_string.py::test_progre
