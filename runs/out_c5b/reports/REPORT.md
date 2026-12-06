# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| runner_assert_exit_code_helper | testing_utils | pass | pass | pass | 9/9 | pass | pass | not run | not run |

Variation: min pair distance None, mean None, 1 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- echo_with_prefix_formatting: no candidate passed the checks: feature tests fail after the change: tests/test_feature_echo_with_prefix_formatting.py::test_echo_formatted_styles_applied
F                                                                        [100
- cli_runner_env_context: no candidate passed the checks: feature tests fail after the change: tests/test_feature_cli_runner_env_context.py::test_env_is_context_manager_decorated, tests/test_feature_cli_runner_env_context.py::test_env_multiple_variables, tes
- option_prompt_suffix: no candidate passed the checks: feature tests fail after the change: tests/test_feature_option_prompt_suffix.py::test_bool_flag_prompt_ignores_suffix, tests/test_feature_option_prompt_suffix.py::test_custom_prompt_suffix_used_in_pro
