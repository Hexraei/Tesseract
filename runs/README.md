# runs/

One folder per factory run (`runs/out_<name>`), each written with its own `TF_OUT`. Every run is kept, including the ones that
produced nothing, because the record of what failed is part of the evidence. Inside a run folder: `specs.json` (the features
proposed), `tasks/` (Harbor packages), `reports/` (one card per task, Docker results, tamper results), `logs/` (Harbor output).
The command line and console log of each run are in `../run_logs/`.

## Where the shipped tasks live

| Task | Folder |
|---|---|
| dynamic_shell_completion | `../out/tasks/dynamic_shell_completion` (the first run, default output folder) |
| typed_context_object | `runs/out_b/tasks/typed_context_object` |
| enum_param_type | `runs/out_v/tasks/enum_param_type` |
| completion_item_hidden | `runs/out_mv2/tasks/completion_item_hidden` |
| custom_help_sections | `runs/out_chs/tasks/custom_help_sections` |
| runner_assert_exit_code_helper | `runs/out_c5b/tasks/runner_assert_exit_code_helper` |
| style_hyperlink | `runs/out_q2/tasks/style_hyperlink` |
| option_aliases | `runs/out_q3/tasks/option_aliases` |
| regex_param_type | `runs/out_q3/tasks/regex_param_type` |
| help_options_ordering | `runs/out_q4e/tasks/help_options_ordering` |
| format_file_size | `runs/out_q5b/tasks/format_file_size` |
| hinted_click_exception | `runs/out_q5a/tasks/hinted_click_exception` |
| case_insensitive_choice_type | `runs/out_q5a/tasks/case_insensitive_choice_type` |
| option_default_factory | `runs/out_q5d/tasks/option_default_factory` |
| get_cache_dir_helper | `runs/out_q5e/tasks/get_cache_dir_helper` |
| normalize_output_for_testing_helper | `runs/out_q5e/tasks/normalize_output_for_testing_helper` |
| split_option_args_helper | `runs/out_q5e/tasks/split_option_args_helper` |
| truncate_text_helper | `runs/out_q5e/tasks/truncate_text_helper` |
| deprecated_command_decorator | `runs/out_q5a/tasks/deprecated_command_decorator` |

Every other folder here is a run whose candidates were dropped, or passed Harbor but failed one of our own gates; `../REPORT.md` lists each candidate with its reason.
