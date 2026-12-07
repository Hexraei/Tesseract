# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|

Variation: min pair distance None, mean None, 0 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- option_prompt_suffix: no candidate passed the checks: feature tests fail after the change: tests/test_feature_option_prompt_suffix.py::test_bool_flag_prompt_unaffected_by_suffix, tests/test_feature_option_prompt_suffix.py::test_option_prompt_suffix_custo
- path_type_resolve_symlinks: no candidate passed the checks: feature tests fail after the change: tests/test_feature_path_type_resolve_symlinks.py::test_path_resolve_symlinks_default_is_false, tests/test_feature_path_type_resolve_symlinks.py::test_path_resolve_
- completion_describe_flag: no candidate passed the checks: edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0)
The first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:
--- exact text of
- decorator_command_aliases: no candidate passed the checks: an ANCHOR block was not understood: the line right after `<<<<<<< ANCHOR AFTER` (or BEFORE) must be exactly ONE existing line of the file, with nothing else (no decorator line above it), then a line `
- termui_prompt_show_default: no candidate passed the checks: feature tests fail after the change: tests/test_feature_termui_prompt_show_default.py::test_prompt_show_default_default_is_false, tests/test_feature_termui_prompt_show_default.py::test_prompt_show_def
- runner_mix_stderr: no candidate passed the checks: existing tests broke: tests/test_testing.py::test_capture_fd_faulthandler, tests/test_testing.py::test_capture_fd_logging_handler, tests/test_testing.py::test_capture_fd_nesting, tests/test_testing.py
