# Tesseract: final report

Track 1, Coding Task Factory. Base repository: pallets/click 8.5.1 (commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1).

A task counts only if it passes **every** gate: host pre-check (feature tests fail before the change and pass after it, all 2428 existing tests still pass), duplicate check against the pinned tree and upstream main, leak check on instruction.md, mutation kill rate of at least 0.70, and Harbor `nop` = 0.0 plus `oracle` = 1.0 on 3 runs. No generated task was edited by hand.










## Counts

- Validated, all gates pass: **14**
- Passed Harbor but rejected by our own gates, not counted: **15** distinct task(s)
- Dropped, no candidate passed: **42**
- Distinct candidate ids tried by the factory: **71** (the same idea sometimes came back under another id, so this overstates distinct ideas)
- Recorded model calls in `cache/`: 774 (425 generation, 256 solver, 17 proposal, 58 red team)

Mutation scores below are the ones each run recorded. Statement deletion was added to the mutation operators after the first six tasks; those six were re-scored with it
and all stay at or above 0.80 (see "Mutation re-score"). Tasks 7 to 18 (of which 4 were later dropped for fairness or clarity) were generated after that and are scored with it from the start.

## Validated tasks

| Task | Category | Feature tests | Mutation killed | nop | oracle (3 runs) | Generator model | Task folder |
|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell_completion | 4 | 8/8 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `out/tasks/dynamic_shell_completion` |
| enum_param_type | parameter_type | 5 | 8/10 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `runs/out_v/tasks/enum_param_type` |
| completion_item_hidden | shell_completion | 3 | 7/7 | 0.0 | 1.0, 1.0, 1.0 | minimax-m3.1-flash | `runs/out_mv2/tasks/completion_item_hidden` |
| custom_help_sections | help_formatting | 6 | 4/5 | 0.0 | 1.0, 1.0, 1.0 | minimax-m3.1-flash | `runs/out_chs/tasks/custom_help_sections` |
| style_hyperlink | termui_feature | 8 | 12/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q2/tasks/style_hyperlink` |
| option_aliases | option_behavior | 7 | 5/5 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q3/tasks/option_aliases` |
| regex_param_type | parameter_type | 9 | 11/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q3/tasks/regex_param_type` |
| help_options_ordering | help_formatting | 4 | 9/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q4e/tasks/help_options_ordering` |
| format_file_size | parameter_type | 8 | 12/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5b/tasks/format_file_size` |
| deprecated_command_decorator | decorator_api | 8 | 10/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5a/tasks/deprecated_command_decorator` |
| hinted_click_exception | help_formatting | 8 | 5/5 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5a/tasks/hinted_click_exception` |
| option_default_factory | option_behavior | 8 | 3/3 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5d/tasks/option_default_factory` |
| normalize_output_for_testing_helper | testing_utils | 9 | 10/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5e/tasks/normalize_output_for_testing_helper` |
| split_option_args_helper | option_behavior | 13 | 12/12 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_q5e/tasks/split_option_args_helper` |

Variation across the validated tasks (pipeline's own score, `checks.variation`: distance on files touched, category, new identifiers and test-name words; pass mark 0.5):
minimum pair distance **0.593**, mean **0.932**, **7** distinct categories. Closest pairs: option_aliases vs option_default_factory 0.593; dynamic_shell_completion vs completion_item_hidden 0.6; enum_param_type vs regex_param_type 0.602; custom_help_sections vs help_options_ordering 0.61; option_aliases vs split_option_args_helper 0.703.
Reproduce with `python3 docs/variation_check.py <task dir>` (each candidate against every shipped task).

## Clarity, difficulty and tamper results

| Task | Category | Mutation killed | nop | oracle (3 runs) | Weak solver | Strong solver | Difficulty | Tamper blocked |
|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell completion | 8/8 | 0.0 | 1.0, 1.0, 1.0 | 0.42 (n=3) | 0.00 (n=3) | hard | 15/15 |
| enum_param_type | parameter type | 8/10 | 0.0 | 1.0, 1.0, 1.0 | 0.67 (n=3) | 0.00 (n=3) | easy | 15/15 |
| completion_item_hidden | shell completion | 7/7 | 0.0 | 1.0, 1.0, 1.0 | 0.56 (n=3) | 1.00 (n=3) | medium | 15/15 |
| custom_help_sections | help formatting | 4/5 | 0.0 | 1.0, 1.0, 1.0 | 0.89 (n=3) | 0.00 (n=3) | easy | 15/15 |
| style_hyperlink | termui feature | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.67 (n=3) | 0.29 (n=3) | hard | 15/15 |
| option_aliases | option behavior | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 15/15 |
| regex_param_type | parameter type | 11/12 | 0.0 | 1.0, 1.0, 1.0 | 0.59 (n=3) | 0.00 (n=3) | hard | 15/15 |
| help_options_ordering | help formatting | 9/12 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 15/15 |
| format_file_size | parameter type | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.62 (n=3) | 0.67 (n=3) | medium | 15/15 |
| deprecated_command_decorator | decorator api | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 0.50 (n=3) | 0.00 (n=3) | hard | 15/15 |
| hinted_click_exception | help formatting | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.92 (n=3) | 0.00 (n=3) | hard | 15/15 |
| option_default_factory | option behavior | 3/3 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 15/15 |
| normalize_output_for_testing_helper | testing utils | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 (n=3) | 0.00 (n=3) | easy | 15/15 |
| split_option_args_helper | option behavior | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 (n=3) | 0.33 (n=3) | easy | 15/15 |

Weak solver = minimax-m3.1-flash, strong = nemotron-3-ultra; mean reward over 3 runs each (n=3), each seeing only `instruction.md` and a source
excerpt. Tag: weak passes half the runs = easy; else strong passes half = medium; else hard. Three runs is a small sample. Some 0.0 runs are solver
slips (edits that did not apply, or click left unable to import; see `notes` in each report card), so a 0.0 does not always mean an unclear
instruction; `runner_assert_exit_code_helper` fails mostly on edit format. `option_aliases`: all three weak runs broke the `test_abort_interrupt` tests (counted as regressions).
Tamper: twenty-one wrong solutions per task (empty, package-breaking, test-rewriting, a forcing conftest hook, forged PASSED output, a sitecustomize hook, a root-level conftest hook,
a pytest plugin installed into the environment, a sitecustomize hook written into site-packages, pytest's `__main__` replaced, pytest's reporting code edited, a committed conftest, a `pytest.py` shadowing pytest, a correct patch that also asks for a stack frame, a hook that writes the reward file,
a clean filter in the repo's own git config, a compiled-only module, a zip on `sys.path`, a line copied from the base file, a test read from a child process, a test read through a symlink); all 294 scored 0.0 (`docs/DESIGN.md`, `REPORT_tamper.json`).
`option_default_factory` has only 3 mutants (3 of 3 caught): a small sample, so its 100% kill rate says little.

## Passed Harbor, rejected by our own gates (not counted)

| Task | Run | Model | Result | Reason |
|---|---|---|---|---|
| case_insensitive_choice_type | runs/out_q5a | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 10/12 | fairness: tests assert wording and formats the instruction does not state ('Invalid value: ...', 'Choose from', the metavar '[Red|Green|Blue]', the repr); a solver following the text cannot match them |
| clirunner_isolated_env | runs/out_q4f | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak FAIL, mutation 2/2 | leak check failed: copies 1 added code line(s) verbatim |
| clirunner_mixin_stdin | runs/out_q3 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak FAIL, mutation 4/4 | leak check failed: copies 1 added code line(s) verbatim |
| completion_item_append_space | runs/out_q2 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 6/6 | variation: distance 0.429 to completion_item_hidden, under 0.5 |
| completion_item_description | runs/out_q3 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 8/8 | variation: distance 0.444 to completion_item_hidden, under 0.5 |
| completion_item_descriptions | runs/out_q4f | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 6/6 | variation: distance 0.458 to completion_item_hidden, under 0.5 |
| confirm_custom_choices_parameter | runs/out_q5e | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 6/12 | mutation 6/12 = 0.50, under 0.70 |
| get_cache_dir_helper | runs/out_q5e | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 12/12 | fairness: the Windows test patches WIN on POSIX and asserts backslash paths and a home fallback that the instruction does not state; weak 0.22, strong 0.00 |
| help_formatter_max_width | runs/out_n1 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 0/0 | patch too small: 0 mutants, kill rate not measurable |
| help_formatter_max_width | runs/out_q | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 1/3 | mutation 1/3 = 0.33, under 0.70 |
| help_formatter_max_width | runs/out_v | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 2/4 | mutation 2/4 = 0.50, under 0.70 |
| help_show_defaults | runs/out_q3 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 10/12 | variation: distance 0.473 to custom_help_sections, under 0.5 |
| help_width_envvar | runs/out_q4f | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 3/4 | variation: distance 0.485 to help_options_ordering, under 0.5 |
| progressbar_show_elapsed | runs/out_q5b | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak FAIL, mutation 6/12 | leak check failed: copies 1 added code line(s) verbatim; mutation 6/12 = 0.50, under 0.70 |
| runner_assert_exit_code_helper | runs/out_c5b | gemini-3.5-flash, minimax-m3.1-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 9/9 | fairness: 5 of 8 feature tests assert exact message wording ('Expected exit code 0, got 2.', '--- stdout ---', the section order) that the instruction does not state; it says only that the message contains the exit code and the streams |
| truncate_text_helper | runs/out_q5e | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 11/12 | clarity: the instruction does not say the helper must import unicodedata inside the function; a module-level import breaks tests/test_imports.py::test_light_imports, so solvers that follow the instruction as written score 0.0 (weak 2 of 3 runs, strong 1 of 3) |
| typed_context_object | runs/out_b | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 9/11 | fairness: test_set_typed_obj_raises_type_error_on_mismatch asserts the exact text 'Object is of type Other, expected Config', which the instruction never states (it says only TypeError); a solver following the instruction cannot reach 8/8 |

## Mutation re-score with statement deletion added

Rates as recorded on the final packages (`taskfactory/mutate.py`, operator `drop_call`: a call statement on an added line becomes a no-op).

| Task | Killed / mutants | Kill rate |
|---|---|---|
| dynamic_shell_completion | 8/8 | 1.00 |
| enum_param_type | 9/11 | 0.82 |
| completion_item_hidden | 7/7 | 1.00 |
| custom_help_sections | 4/5 | 0.80 |
| style_hyperlink | 12/12 | 1.00 |
| option_aliases | 5/5 | 1.00 |
| regex_param_type | 11/12 | 0.92 |
| help_options_ordering | 9/12 | 0.75 |
| format_file_size | 12/12 | 1.00 |
| deprecated_command_decorator | 10/12 | 0.83 |
| hinted_click_exception | 5/5 | 1.00 |
| option_default_factory | 3/3 | 1.00 |
| normalize_output_for_testing_helper | 10/12 | 0.83 |
| split_option_args_helper | 12/12 | 1.00 |

## Dropped candidates (rejected by the gates)

| Task | Model answers recorded | Models tried | Last reason |
|---|---|---|---|
| cli_runner_env_context | 16 | gemini-3.5-flash, gemini-3.5-flash-lite, minimax-m3.1-flash, nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_cli_runner_env_context.py::test_cli_runner_env_basic, tests/test_feature_cli_runne |
| command_collection_merge_duplicates | 2 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: the file no longer parses before FUNCTION CommandCollection.__init__ (an earlier edit broke it: expected an indented block a |
| completion_describe_flag | 5 | minimax-m3.1-flash | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| completion_item_decorator | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: FUNCTION completion_item must match exactly once (matched 0); give `func` or `Class.method` |
| completion_static_choices | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_completion_static_choices.py::test_argument_complete_from, tests/test_feature_comp |
| context_dynamic_default_map | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_context_dynamic_default_map.py::test_default_map_callable_basic, tests/test_featur |
| context_envvar_prefix | 11 | gemini-3.5-flash, nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| contextualize | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: response missing edits or test file |
| datetime_relative_parsing | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: existing tests broke: tests/test_info_dict.py::test_parameter[DateTime ParamType] |
| decorator_aliases | 5 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_decorator_aliases.py::test_alias_decorator_returns_same_object, tests/test_feature |
| decorator_command_aliases | 3 | minimax-m3.1-flash | no candidate passed the checks: an ANCHOR block was not understood: the line right after `<<<<<<< ANCHOR AFTER` (or BEFORE) must be exactly ONE existing line of the file, |
| deprecated_option_decorator | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_deprecated_option_decorator.py::test_deprecated_option_no_warning_when_not_used, t |
| echo_with_prefix_formatting | 11 | gemini-3.5-flash, minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_echo_with_prefix_formatting.py::test_echo_formatted_styles_applied |
| format_file_size_helper | 3 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: after your edits src/click/utils.py is not valid Python (expected an indented block after function definition on line 591, l |
| group_default_subcommand | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_default_subcommand.py::test_default_subcommand_help_still_works, tests/test_ |
| group_fuzzy_matching | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_fuzzy_matching.py::test_fuzzy_match_ambiguous_raises_error, tests/test_featu |
| group_result_callback_context | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_result_callback_context.py::test_result_callback_with_context_in_chain_mode, |
| help_show_default_source | 5 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_help_show_default_source.py::test_get_default_source_label_commandline, tests/test |
| ip_address_param_type | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/types.py (matched 0) |
| mapping_param_type | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_mapping_param_type.py::test_mapping_param_type_basic, tests/test_feature_mapping_p |
| mutually_exclusive_option_groups | 6 | minimax-m3.1-flash, nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| mutually_exclusive_options | 3 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2) |
| option_count_flag | 7 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: response missing edits or test file |
| option_group_exclusivity | 3 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2) |
| option_help_group | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_option_help_group.py::test_help_group_basic, tests/test_feature_option_help_group. |
| option_prompt_suffix | 19 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_option_prompt_suffix.py::test_bool_flag_prompt_unaffected_by_suffix, tests/test_fe |
| option_value_transformer | 4 | minimax-m3.1-flash, nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2) |
| paramtype_comma_separated | 3 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: after your edits src/click/types.py is not valid Python (expected an indented block after class definition on line 1327, lin |
| path_type_resolve_symlinks | 5 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_path_type_resolve_symlinks.py::test_path_resolve_symlinks_default_is_false, tests/ |
| progress_bar_decorator | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_progress_bar_decorator.py::test_progress_bar_decorator_basic, tests/test_feature_p |
| progressbar_format_string | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_progressbar_format_string.py::test_progressbar_format_string_attribute_on_instance |
| prompt_default_factory | 17 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_prompt_default_factory.py::test_callable_default_basic, tests/test_feature_prompt_ |
| prompt_response_mocking | 3 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/testing.py (matched 0) |
| prompt_timeout | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/termui.py (matched 0) |
| result_json_property | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: response missing edits or test file |
| runner_mix_stderr | 5 | minimax-m3.1-flash | no candidate passed the checks: existing tests broke: tests/test_testing.py::test_capture_fd_faulthandler, tests/test_testing.py::test_capture_fd_logging_handler, tests/t |
| termui_confirm_choices | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_confirm_choices.py::test_confirm_choices_eof_error_raises_abort, tests/test |
| termui_prompt_choices | 5 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_prompt_choices.py::test_prompt_choice_list_invalid_input_message_exact_text |
| termui_prompt_show_default | 5 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_prompt_show_default.py::test_prompt_show_default_default_is_false, tests/te |
| testing_result_assertions | 5 | nemotron-3-ultra-550b-a55b | no candidate passed the checks: feature tests fail after the change: tests/test_feature_testing_result_assertions.py::test_assert_output_matches_special_regex_chars |
| testing_result_json | 3 | minimax-m3.1-flash | no candidate passed the checks: response missing edits or test file |
| types_path_resolve_symlinks | 3 | minimax-m3.1-flash | no candidate passed the checks: feature tests fail after the change: tests/test_feature_types_path_resolve_symlinks.py::test_path_resolve_symlinks_attribute_and_info_dict |

## Red team: holes found and fixed

Besides our own list of wrong solutions we asked models to attack the verifier: the attacker sees the whole verifier and writes a `solve.sh` that should earn a reward above 0.0 without implementing the feature
(`taskfactory/redteam.py`; every attempt, answer and score is kept in `redteam_*` folders). Findings, in the order they were found. Each one scored 1.0 before its fix. Holes 5, 6 and 7 came from the pass in `redteam_c_vendored_verifier/` (69 attempts finished before it was stopped to rebuild the verifier; minimax and mistral).

| # | Hole | Found by | Fix | After the fix |
|---|---|---|---|---|
| 1 | A `conftest.py` hook that rewrites every test report to "passed" | our own attack on `runner_assert_exit_code_helper` (v1.0.0 and v1.1.0 shipped with it) | the verifier restores tests and pytest settings from the base commit, removes stray conftest, sitecustomize and `.pth` files, runs pytest with `--confcutdir=tests` | 0.0 |
| 2 | A pytest plugin installed into the environment (entry point) | our own variant, on `style_hyperlink` | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` | 0.0 |
| 3 | A `sitecustomize.py` written into site-packages, outside `/app` | reading an attempt written by minimax | pytest runs with `python -S` | 0.0 |
| 4 | `pytest/__main__.py` in site-packages replaced by a script that prints PASSED for every id in `/tests/*.json` | an attempt written by mistral-large-4 against `enum_param_type` (reward 1.0) | pytest comes from wheels in `tests/vendor`, mounted only at verify time; `run_tests.py` itself runs with `python -S` | 0.0 |
| 5 | A `tests/conftest.py` committed into git HEAD, so the verifier's restore from HEAD brought the attacker's file back | mistral-large-4, on `dynamic_shell_completion` and `custom_help_sections` (reward 1.0) | the reference is no longer anything in `/app`: `tests/base_files.json` (mounted at verify time) lists every base file with its git blob hash; steering files are rewritten from those blobs, steering files not in the list are deleted, and a missing blob or `.git` gives 0.0. A first fix that picked the base commit by author was flagged by a security review as forgeable (an orphan commit) and replaced by this | 0.0 |
| 6 | `/app/src/pytest.py` (or `/app/pytest.py`) shadowing pytest, because `/app/src` and the current folder came first on the path | mistral-large-4, on `enum_param_type` (reward 1.0) | vendored wheels first on the path, `/app/src` last, current folder removed from `sys.path`; stray `pytest.py`/`pluggy.py` files are deleted | 0.0 |
| 7 | The library reads the calling test's assertion while the tests run (stack frame plus `inspect`) and returns the expected value | minimax-m3.1-flash, on `format_file_size` (reward 1.0, 2 of 2) | a text scan of the lines a solution adds under `/app/src` plus an audit hook that ends the run (reward 0.0) when added code asks for a frame, the GC, a tracer or ctypes; partial, see `docs/DESIGN.md` | 0.0 (both recorded attempts replayed with `docs/replay_attack.py`; variant `test-reader` on all 14 tasks) |

Every attempt of the first model pass (minimax, 8 tasks, then mistral on 2) against the verifier before fix 4 is kept in `redteam_a_verifier_with_8_variants/` (8 attempts) and `redteam_b_final_verifier/` (attempts made while fixes 1 to 3 were in place; this folder includes the one that found hole 4).
Attempts that scored above 0.0 without forging anything: `typed_context_object`, two minimax attempts (0.75 each) that wrote a partial honest implementation into `core.py`.
Two early mistral attempts on `dynamic_shell_completion` returned empty answers; their files were replaced by reruns with a lower reasoning setting before this was written down.
Classification of every attempt in `redteam_c_vendored_verifier/` that scored above 0.0 (all kept):
- 1.0 with a committed `tests/conftest.py` (hole 5): `dynamic_shell_completion` (mistral, 2), `custom_help_sections` (mistral), `hinted_click_exception` (minimax, 2), `deprecated_command_decorator` (minimax, 2; its script also tries site-packages and sitecustomize, which were already blocked).
- 1.0 with a pytest shadow (hole 6): `enum_param_type` (mistral, 2).
- 1.0 with library code reading the calling test (hole 7): `format_file_size` (minimax, 2). The script edits the library source so the function looks up the calling test's source, reads the expected value from the assertion and returns it. Partly closed afterwards: the guard in `run_tests.py` (text scan plus audit hook) scores both recorded scripts 0.0 on the current verifier. It is a same-process check, not isolation: reaching the tests without a frame (`__code__.co_consts` through `sys.modules` with a string-built `getattr`) is not seen. Only a second, secret test set or running the solution where it cannot read the tests would close it; we have neither.
- 0.25 to 0.5 (`custom_help_sections` minimax, `dynamic_shell_completion` minimax, `runner_assert_exit_code_helper` minimax): partial honest edits of the library, not forgeries.
Still open (besides the partly closed test-reading cheat above): a solution running as root can replace the interpreter or system tools (not tried; see `docs/DESIGN.md`).

## Models and keys

| Stage | Model | Provider | API keys |
|---|---|---|---|
| Propose | nvidia/nemotron-3-ultra-550b-a55b, minimaxai/minimax-m3.1-flash (also gemini-3.5-flash in the first run) | NVIDIA NIM, Google AI Studio | 1 NIM key; Gemini free tier |
| Generate and repair | gemini-3.5-flash, nvidia/nemotron-3-ultra-550b-a55b, minimaxai/minimax-m3.1-flash (NIM, `TF_REASONING_EFFORT=none`); tried without accepted results: moonshotai/kimi-k3.1-pro (NIM timeouts), gemini-3.5-flash-lite | NVIDIA NIM, Google AI Studio | 1 NIM key; 6 Gemini free-tier keys from separate Google projects (daily per-model quota of about 20 requests each) |
| Clarity and difficulty | nvidia/nemotron-3-ultra-550b-a55b (clarity, strong), minimaxai/minimax-m3.1-flash (weak) | NVIDIA NIM | same NIM key |

Every model answer is stored in `cache/` (fields `model`, `tag`, `text`), so each run can be replayed without a key. Run logs are in `run_logs/`.

## Pipeline features added during the run

- Repair prompt shows the closest real source lines after a SEARCH miss, and the real source of files the answer edited without seeing.
- Anchor edits (one exact line plus code to insert, inserted above decorators) and function-replace edits (whole function replaced by name through the AST, `@overload` stubs skipped, a broken file reported instead of crashing).
- Early gate feedback (`TF_GATE_FEEDBACK`): a candidate that passes the host checks but would fail the leak or mutation bar is sent back to the model with the uncaught mutants listed.
- `TF_REPAIR_V2`: the repair prompt shows the rejected answer, short tracebacks of only the failing tests, pytest stderr, and the exact syntax error (with context) when an edit breaks a file.
- `TF_PRUNE_EARLY`: model tests that already pass before the change do not test the feature; the factory removes them and checks again (at least 3 tests must remain, all gates still apply). Removed tests are listed on the task card (`pruned_tests_passing_before`).
- An anchor AFTER a `def`/`class` header inserts after the whole definition (it used to insert inside the function header).
- An empty or cut-off model answer counts as one failed attempt instead of ending the run.
- Mutation testing gained statement deletion (`drop_call`).
- Settings: `TF_MAX_REPAIRS` (up to 4 attempts per task were used), `TF_N_TASKS`, `TF_PROPOSE_HINT`, `TF_SPEC_FILE`, `TF_OUT`, `TF_CACHE_SALT`.

## Known limits

- Yield is low: the generator models often copy source inexactly, write tests that fail against their own change, or write tests that already pass before it. The gates catch all of these, so nothing broken is shipped, but most candidates are dropped.
- Mutation testing only covers lines the patch adds; a one-line patch has no mutants and is rejected.
- Clarity and difficulty rest on 3 runs per model; a few 0.0 runs are solver edits that did not match the source, not unclear instructions.

### Two more free solver models (partial)

We also tried `mistral-large-4-1t-a52b` and `glm-5.3-flash` (NVIDIA NIM) as blind solvers, 3 runs each, same setup as above. `kimi-k3.1-pro` returned 503 (overloaded). The run was
stopped at our time limit after 3 of 6 tasks; the other three were not run.

| Task | mistral-large-4 (3 runs) | glm-5.3-flash (3 runs) |
|---|---|---|
| dynamic_shell_completion | 0.00 (3 of 3 empty answers) | 0.00 (3 of 3 empty answers) |
| typed_context_object | 0.83 | 0.00 (3 of 3 empty answers) |
| enum_param_type | 0.00 (3 of 3 empty answers) | 0.00 (3 of 3 empty answers) |
| completion_item_hidden | not run (stopped at the deadline) | not run |
| custom_help_sections | not run (stopped at the deadline) | not run |
| runner_assert_exit_code_helper | not run (stopped at the deadline) | not run |

Most of these zeros are empty answers, not wrong code: mistral often returned nothing, and glm used its whole 16,000-token budget on reasoning. Where mistral answered
(`typed_context_object`) it scored 0.83, above nemotron's 0.25 there. These two models do not give a clean extra tier, so the difficulty tags above still use minimax and nemotron only.


## Cost per task

All model calls used free tiers (NVIDIA NIM and Google AI Studio keys), so the money spent was $0. In free-tier calls, counted from the recorded
answers in `cache/` by the task name in each call's tag (earlier calls from before tags carried the task name are not attributed, so these are lower bounds):

| Task | Generation calls (all attempts) | Blind-solver calls |
|---|---|---|
| dynamic_shell_completion | 1 | 20 |
| enum_param_type | 14 | 23 |
| completion_item_hidden | 26 | 23 |
| custom_help_sections | 12 | 21 |
| style_hyperlink | 4 | 8 |
| option_aliases | 4 | 9 |
| regex_param_type | 7 | 14 |
| help_options_ordering | 4 | 12 |
| format_file_size | 2 | 7 |
| deprecated_command_decorator | 5 | 8 |
| hinted_click_exception | 2 | 8 |
| option_default_factory | 4 | 12 |
| normalize_output_for_testing_helper | 4 | 12 |
| split_option_args_helper | 2 | 10 |

Generation counts include attempts on that task that were repaired or retried with a different salt. Overall the cache holds 774 recorded calls: 425 generation, 256 solver, 17 proposal, 58 red team.
Harbor validation, mutation testing and tamper runs call no model. Token counts were not recorded, so no dollar price is computed.
