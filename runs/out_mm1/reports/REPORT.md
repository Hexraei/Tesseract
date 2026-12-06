# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|

Variation: min pair distance None, mean None, 0 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- option_prompt_suffix: no candidate passed the checks: feature tests fail after the change: tests/test_feature_option_prompt_suffix.py::test_bool_flag_prompt_ignores_suffix, tests/test_feature_option_prompt_suffix.py::test_prompt_default_suffix_unchanged,
- decorator_aliases: no candidate passed the checks: feature tests fail after the change: tests/test_feature_decorator_aliases.py::test_alias_decorator_returns_same_object, tests/test_feature_decorator_aliases.py::test_aliases_listed_in_help, tests/test
- termui_prompt_choices: no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_prompt_choices.py::test_prompt_choice_list_invalid_input_message_exact_text, tests/test_feature_termui_prompt_choices.py::test_prompt_wit
- testing_result_json: no candidate passed the checks: response missing edits or test file
- types_path_resolve_symlinks: no candidate passed the checks: feature tests fail after the change: tests/test_feature_types_path_resolve_symlinks.py::test_path_resolve_symlinks_attribute_and_info_dict, tests/test_feature_types_path_resolve_symlinks.py::test_path
- help_show_default_source: no candidate passed the checks: feature tests fail after the change: tests/test_feature_help_show_default_source.py::test_get_default_source_label_commandline, tests/test_feature_help_show_default_source.py::test_get_default_source_
