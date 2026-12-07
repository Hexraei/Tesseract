# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|

Variation: min pair distance None, mean None, 0 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- group_default_subcommand: no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_default_subcommand.py::test_default_subcommand_help_still_works, tests/test_feature_group_default_subcommand.py::test_default_subcommand_n
- datetime_relative_parsing: no candidate passed the checks: existing tests broke: tests/test_info_dict.py::test_parameter[DateTime ParamType]
- command_collection_merge_duplicates: no candidate passed the checks: edit problem: the file no longer parses before FUNCTION CommandCollection.__init__ (an earlier edit broke it: expected an indented block after class definition on line 2176, line 2177)
- group_result_callback_context: no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_result_callback_context.py::test_result_callback_with_context_in_chain_mode, tests/test_feature_group_result_callback_context.py::test_res
- group_fuzzy_matching: no candidate passed the checks: feature tests fail after the change: tests/test_feature_group_fuzzy_matching.py::test_fuzzy_match_ambiguous_raises_error, tests/test_feature_group_fuzzy_matching.py::test_fuzzy_match_case_sensitive, t
