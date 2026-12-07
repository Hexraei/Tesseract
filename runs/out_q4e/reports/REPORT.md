# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| help_options_ordering | help_formatting | pass | pass | pass | 9/12 | pass | pass | not run | not run |

Variation: min pair distance None, mean None, 1 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- option_count_flag: no candidate passed the checks: response missing edits or test file
- paramtype_comma_separated: no candidate passed the checks: edit problem: after your edits src/click/types.py is not valid Python (expected an indented block after class definition on line 1327, line 1328). The file around that line now reads:
 1322:          
- termui_confirm_choices: no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_confirm_choices.py::test_confirm_choices_eof_error_raises_abort, tests/test_feature_termui_confirm_choices.py::test_confirm_choices_err_p
- testing_result_assertions: no candidate passed the checks: feature tests fail after the change: tests/test_feature_testing_result_assertions.py::test_assert_output_matches_special_regex_chars
F                                                                  
- completion_static_choices: no candidate passed the checks: feature tests fail after the change: tests/test_feature_completion_static_choices.py::test_argument_complete_from, tests/test_feature_completion_static_choices.py::test_complete_from_empty_iterable, t
