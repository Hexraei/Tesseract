# Tesseract run report

Base: click 8.5.1. Pass marks (proposed): mutation kill rate >= 0.7, pair distance >= 0.5, oracle stable over 3 runs.

| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 | Clarity solver | Difficulty |
|---|---|---|---|---|---|---|---|---|---|
| truncate_text_helper | help_formatting | pass | pass | pass | 11/12 | pass | pass | not run | not run |
| confirm_custom_choices_parameter | termui_feature | pass | pass | pass | 6/12 | pass | pass | not run | not run |
| get_cache_dir_helper | context_feature | pass | pass | pass | 12/12 | pass | pass | not run | not run |
| normalize_output_for_testing_helper | testing_utils | pass | pass | pass | 10/12 | pass | pass | not run | not run |
| split_option_args_helper | option_behavior | pass | pass | pass | 12/12 | pass | pass | not run | not run |

Variation: min pair distance 0.705, mean 0.833, 5 distinct categories.

Clarity solver: a second model gets only instruction.md and a source excerpt; the score is its reward under the Harbor rule (1.0 = its change passed all feature tests and no old test broke). Difficulty: weak and strong solver pass rates (proposed thresholds in difficulty.py). Both read 'not run' unless TF_CLARITY=1 or the two model variables were set.

Dropped candidates (rejected by the pipeline, not hand-fixed):

- format_file_size_helper: no candidate passed the checks: edit problem: after your edits src/click/utils.py is not valid Python (expected an indented block after function definition on line 591, line 592). The file around that line now reads:
  586:         
