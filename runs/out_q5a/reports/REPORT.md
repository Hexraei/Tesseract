# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| deprecated_command_decorator | decorator_api | pass | pass | pass | 10/12 | pass | pass | not run | not run |
| hinted_click_exception | help_formatting | pass | pass | pass | 5/5 | pass | pass | not run | not run |
| case_insensitive_choice_type | parameter_type | pass | pass | pass | 10/12 | pass | pass | not run | not run |

Variation: min pair distance 0.85, mean 0.938, 3 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- deprecated_option_decorator: no candidate passed the checks: feature tests fail after the change: tests/test_feature_deprecated_option_decorator.py::test_deprecated_option_no_warning_when_not_used, tests/test_feature_deprecated_option_decorator.py::test_depreca
- completion_item_decorator: no candidate passed the checks: edit problem: FUNCTION completion_item must match exactly once (matched 0); give `func` or `Class.method`
- progress_bar_decorator: no candidate passed the checks: feature tests fail after the change: tests/test_feature_progress_bar_decorator.py::test_progress_bar_decorator_basic, tests/test_feature_progress_bar_decorator.py::test_progress_bar_decorator_empty_it
