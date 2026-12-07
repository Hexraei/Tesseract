# Tesseract: final report

Track 1, Coding Task Factory. Base repository: pallets/click 8.5.1 (commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1).

A task counts only if it passes **every** gate: host pre-check (feature tests fail before the change and pass after it, all 2428 existing tests still pass), duplicate check against the pinned tree and upstream main, leak check on instruction.md, mutation kill rate of at least 0.70, and Harbor `nop` = 0.0 plus `oracle` = 1.0 on 3 runs. No generated task was edited by hand.

## Counts

- Validated, all gates pass: **6**
- Passed Harbor but rejected by our own gates, not counted: **1** distinct task(s), 3 result(s)
- Dropped, no candidate passed: **14**
- Distinct candidates tried by the factory: **21**


Mutation scores below are the ones each run recorded. Statement deletion was added to the mutation operators late; every finished task was re-scored with it and all stay at or above 0.80 (see "Mutation re-score").

## Validated tasks

| Task | Category | Feature tests | Mutation killed | nop | oracle (3 runs) | Generator model | Task folder |
|---|---|---|---|---|---|---|---|
| completion_item_hidden | shell_completion | 3 | 7/7 | 0.0 | 1.0, 1.0, 1.0 | minimax-m3.1-flash | `runs/out_mv2/tasks/completion_item_hidden` |
| custom_help_sections | help_formatting | 6 | 4/5 | 0.0 | 1.0, 1.0, 1.0 | minimax-m3.1-flash | `runs/out_chs/tasks/custom_help_sections` |
| dynamic_shell_completion | shell_completion | 4 | 8/8 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `out/tasks/dynamic_shell_completion` |
| enum_param_type | parameter_type | 5 | 8/10 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `runs/out_v/tasks/enum_param_type` |
| runner_assert_exit_code_helper | testing_utils | 8 | 9/9 | 0.0 | 1.0, 1.0, 1.0 | minimax-m3.1-flash | `runs/out_c5b/tasks/runner_assert_exit_code_helper` |
| typed_context_object | context_feature | 8 | 9/11 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_b/tasks/typed_context_object` |

Variation across the validated tasks (pipeline's own score, `checks.variation`: distance on files touched, category, new identifiers and test-name words; pass mark 0.5): minimum pair distance **0.6**, mean **0.942**, **5** distinct categories. Pairs: dynamic_shell_completion vs typed_context_object 0.868; dynamic_shell_completion vs enum_param_type 0.989; dynamic_shell_completion vs completion_item_hidden 0.6; dynamic_shell_completion vs custom_help_sections 0.902; dynamic_shell_completion vs runner_assert_exit_code_helper 0.993; typed_context_object vs enum_param_type 0.986; typed_context_object vs completion_item_hidden 0.985; typed_context_object vs custom_help_sections 0.87; typed_context_object vs runner_assert_exit_code_helper 0.979; enum_param_type vs completion_item_hidden 0.989; enum_param_type vs custom_help_sections 0.993; enum_param_type vs runner_assert_exit_code_helper 0.993; completion_item_hidden vs custom_help_sections 0.993; completion_item_hidden vs runner_assert_exit_code_helper 0.993; custom_help_sections vs runner_assert_exit_code_helper 0.99.

## Clarity, difficulty and tamper results

| Task | Category | Mutation killed | nop | oracle (3 runs) | Weak solver | Strong solver | Difficulty | Tamper blocked |
|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell completion | 8/8 | 0.0 | 1.0, 1.0, 1.0 | 0.42 (n=3) | 0.00 (n=3) | hard | 7/7 |
| typed_context_object | context feature | 9/11 | 0.0 | 1.0, 1.0, 1.0 | 0.75 (n=3) | 0.25 (n=3) | hard | 7/7 |
| enum_param_type | parameter type | 8/10 | 0.0 | 1.0, 1.0, 1.0 | 0.67 (n=3) | 0.00 (n=3) | easy | 7/7 |
| completion_item_hidden | shell completion | 7/7 | 0.0 | 1.0, 1.0, 1.0 | 0.56 (n=3) | 1.00 (n=3) | medium | 7/7 |
| custom_help_sections | help formatting | 4/5 | 0.0 | 1.0, 1.0, 1.0 | 0.89 (n=3) | 0.00 (n=3) | easy | 7/7 |
| runner_assert_exit_code_helper | testing utils | 9/9 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 7/7 |

Weak solver = minimax-m3.1-flash, strong = nemotron-3-ultra; mean reward over 3 runs each (n=3), each seeing only `instruction.md` and a source
excerpt. Tag: weak passes half the runs = easy; else strong passes half = medium; else hard. Three runs is a small sample. Some 0.0 runs are solver
slips (edits that did not apply, or click left unable to import; see `notes` in each report card), so a 0.0 does not always mean an unclear
instruction; `runner_assert_exit_code_helper` fails mostly on edit format. Tamper: seven wrong solutions per task (empty, package-breaking,
test-rewriting, a forcing conftest hook, forged PASSED output, a sitecustomize hook, a root-level conftest hook); all 42 scored 0.0 (`docs/DESIGN.md`, `REPORT_tamper.json`).

## Passed Harbor, rejected by our own gates (not counted)

| Task | Run | Model | Result | Reason |
|---|---|---|---|---|
| help_formatter_max_width | runs/out_n1 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 0/0 | patch too small: 0 mutants, kill rate not measurable |
| help_formatter_max_width | runs/out_q | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 1/3 | mutation 1/3 = 0.33, under 0.70 |
| help_formatter_max_width | runs/out_v | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 2/4 | mutation 2/4 = 0.50, under 0.70 |

## Mutation re-score with statement deletion added

Re-run on the final packages (`taskfactory/mutate.py`, operator `drop_call`: a call statement on an added line becomes a no-op).

| Task | Killed / mutants | Kill rate |
|---|---|---|
| dynamic_shell_completion | 8/8 | 1.00 |
| typed_context_object | 9/11 | 0.82 |
| enum_param_type | 9/11 | 0.82 |
| completion_item_hidden | 7/7 | 1.00 |
| custom_help_sections | 4/5 | 0.80 |
| runner_assert_exit_code_helper | 9/9 | 1.00 |

## Dropped candidates (rejected by the gates)

| Task | Model answers recorded | Models tried | Last reason |
|---|---|---|---|
| cli_runner_env_context | 9 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | feature tests fail after the change: tests/test_feature_cli_runner_env_context.py::test_cli_runner_env_basic, tests/test_feature_cli_runner_ |
| context_envvar_prefix | 11 | gemini-3.5-flash, nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| echo_with_prefix_formatting | 10 (two runs) | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_echo_with_prefix_formatting.py::test_echo_formatted_styles_applied |
| decorator_aliases | 5 | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_decorator_aliases.py::test_alias_decorator_returns_same_object, tests/test_feature_d |
| help_show_default_source | 5 | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_help_show_default_source.py::test_get_default_source_label_commandline, tests/test_f |
| mutually_exclusive_option_groups | 6 | minimax-m3.1-flash, nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2) |
| option_prompt_suffix | 6 | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_option_prompt_suffix.py::test_bool_flag_prompt_ignores_suffix, tests/test_feature_op |
| option_value_transformer | 4 | minimax-m3.1-flash, nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 2) |
| prompt_default_factory | 17 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | feature tests fail after the change: tests/test_feature_prompt_default_factory.py::test_callable_default_basic, tests/test_feature_prompt_de |
| prompt_response_mocking | 3 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/testing.py (matched 0) |
| regex_param_type | 4 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/types.py (matched 0) |
| termui_prompt_choices | 5 | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_termui_prompt_choices.py::test_prompt_choice_list_invalid_input_message_exact_text,  |
| testing_result_json | 3 | minimax-m3.1-flash | response missing edits or test file |
| types_path_resolve_symlinks | 3 | minimax-m3.1-flash | feature tests fail after the change: tests/test_feature_types_path_resolve_symlinks.py::test_path_resolve_symlinks_attribute_and_info_dict,  |

cli_runner_env_context and option_prompt_suffix were tried again in `runs/out_c5` and `runs/out_c5b` and were dropped again; their answer counts above are from the earlier runs and do not include those.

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
- Clarity and difficulty rest on 2 runs per model; a few 0.0 runs are solver edits that did not match the source, not unclear instructions.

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
| typed_context_object | 3 | 19 |
| enum_param_type | 14 | 14 |
| completion_item_hidden | 26 | 14 |
| custom_help_sections | 12 | 15 |
| runner_assert_exit_code_helper | 7 | 16 |

Generation counts include attempts on that task that were repaired or retried with a different salt. Overall the cache holds 304 recorded calls: 202 generation, 98 solver, 4 proposal.
Harbor validation, mutation testing and tamper runs call no model. Token counts were not recorded, so no dollar price is computed.
