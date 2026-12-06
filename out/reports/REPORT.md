# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell_completion | pass | pass | pass | 8/8 | pass | pass | not run | not run |

Variation: min pair distance None, mean None, 1 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- mutually_exclusive_option_groups: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0)
The first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:
--- exact text of
- regex_param_type: no candidate passed the checks: feature tests fail after the change: tests/test_feature_regex_param_type.py::test_regex_factory_function, tests/test_feature_regex_param_type.py::test_regex_group_zero, tests/test_feature_regex_param_
- prompt_response_mocking: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/testing.py (matched 0)
The first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:
--- exact text
- custom_help_sections: no candidate passed the checks: these feature tests already PASS before the change (all must fail): tests/test_feature_custom_help_sections.py::test_command_format_custom_sections_default_noop
