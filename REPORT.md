# Tesseract: final report

Track 1, Coding Task Factory. Base repository: pallets/click 8.5.1 (commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1).

A task counts only if it passes **every** gate: host pre-check (feature tests fail before the change and pass after it, all 2428 existing tests still pass), duplicate check against the pinned tree and upstream main, leak check on instruction.md, mutation kill rate of at least 0.70, and Harbor `nop` = 0.0 plus `oracle` = 1.0 on 3 runs. No generated task was edited by hand.

## Counts

- Validated, all gates pass: **3**
- Passed Harbor but rejected by our own gates, not counted: **1** distinct task(s), 3 result(s)
- Dropped, no candidate passed: **9**
- Assisted tasks (written by Claude Code, validated by the same gates, listed separately below, NOT counted as factory output): **2**, both pass every gate
- Distinct candidates tried by the factory: **13**

## Validated tasks

| Task | Category | Feature tests | Mutation killed | nop | oracle (3 runs) | Generator model | Task folder |
|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell_completion | 4 | 8/8 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `out/tasks/dynamic_shell_completion` |
| enum_param_type | parameter_type | 5 | 8/10 | 0.0 | 1.0, 1.0, 1.0 | gemini-3.5-flash | `runs/out_v/tasks/enum_param_type` |
| typed_context_object | context_feature | 8 | 9/11 | 0.0 | 1.0, 1.0, 1.0 | nemotron-3-ultra-550b-a55b | `runs/out_b/tasks/typed_context_object` |

Variation across the validated tasks (pipeline's own score, `checks.variation`: distance on files touched, category, new identifiers and test-name words; pass mark 0.5): minimum pair distance **0.868**, mean **0.948**, **3** distinct categories. Pairs: dynamic_shell_completion vs typed_context_object 0.868; dynamic_shell_completion vs enum_param_type 0.989; typed_context_object vs enum_param_type 0.986.

Clarity solver and difficulty checks: **not run** (model quota and time). They are implemented in `taskfactory/clarity.py` and `taskfactory/difficulty.py`.

## Passed Harbor, rejected by our own gates (not counted)

| Task | Run | Model | Result | Reason |
|---|---|---|---|---|
| help_formatter_max_width | runs/out_n1 | nemotron-3-ultra-550b-a55b | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 0/0 | patch too small: 0 mutants, kill rate not measurable |
| help_formatter_max_width | runs/out_q | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 1/3 | mutation 1/3 = 0.33, under 0.70 |
| help_formatter_max_width | runs/out_v | gemini-3.5-flash | nop 0.0, oracle 1.0, 1.0, 1.0, leak pass, mutation 2/4 | mutation 2/4 = 0.50, under 0.70 |

## Dropped candidates (rejected by the gates)

| Task | Model answers recorded | Models tried | Last reason |
|---|---|---|---|
| cli_runner_env_context | 9 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | feature tests fail after the change: tests/test_feature_cli_runner_env_context.py::test_cli_runner_env_basic, tests/test_feature_cli_runner_ |
| completion_item_hidden | 23 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | feature tests fail after the change: tests/test_feature_completion_item_hidden.py::test_hidden_false_items_included_in_complete_output, test |
| context_envvar_prefix | 11 | gemini-3.5-flash, nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| custom_help_sections | 3 | nemotron-3-ultra-550b-a55b | these feature tests already PASS before the change (all must fail): tests/test_feature_custom_help_sections.py::test_command_format_custom_s |
| mutually_exclusive_option_groups | 3 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| option_value_transformer | 2 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/core.py (matched 0) |
| prompt_default_factory | 17 | gemini-3.5-flash, gemini-3.5-flash-lite, nemotron-3-ultra-550b-a55b | feature tests fail after the change: tests/test_feature_prompt_default_factory.py::test_callable_default_basic, tests/test_feature_prompt_de |
| prompt_response_mocking | 3 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/testing.py (matched 0) |
| regex_param_type | 4 | nemotron-3-ultra-550b-a55b | edit problem: SEARCH block must match exactly once in src/click/types.py (matched 0) |

## Assisted tasks (written by Claude Code, validated by the factory; NOT counted as factory output)

These were written by hand by Claude Code, not by the factory's generator model, and then put through exactly the same gates. See `ASSISTED.md`.

| Task | Category | Feature tests | Leak | Mutation killed | nop | oracle (3 runs) | All gates | Task folder |
|---|---|---|---|---|---|---|---|---|
| parse_size_helper | utility_function | 36 | pass | 12/12 | 0.0 | 1.0, 1.0, 1.0 | yes | `runs/out_a/tasks/parse_size_helper` |
| comma_list_param_type | parameter_type | 7 | pass | 4/5 | 0.0 | 1.0, 1.0, 1.0 | yes | `runs/out_a/tasks/comma_list_param_type` |

## Models and keys

| Stage | Model | Provider | API keys |
|---|---|---|---|
| Propose | nvidia/nemotron-3-ultra-550b-a55b (also gemini-3.5-flash in the first run) | NVIDIA NIM, Google AI Studio | 1 NIM key; Gemini free tier |
| Generate and repair | gemini-3.5-flash, nvidia/nemotron-3-ultra-550b-a55b; tried without accepted results: moonshotai/kimi-k3.1-pro (NIM timeouts), gemini-3.5-flash-lite | NVIDIA NIM, Google AI Studio | 1 NIM key; 6 Gemini free-tier keys from separate Google projects (daily per-model quota of about 20 requests each) |
| Clarity and difficulty | not run | | |

Every model answer is stored in `cache/` (fields `model`, `tag`, `text`), so each run can be replayed without a key. Run logs are in `run_logs/`.

## Pipeline features added during the run

- Repair prompt shows the closest real source lines after a SEARCH miss, and the real source of files the answer edited without seeing.
- Anchor edits (one exact line plus code to insert, inserted above decorators) and function-replace edits (whole function replaced by name through the AST, `@overload` stubs skipped, a broken file reported instead of crashing).
- Early gate feedback (`TF_GATE_FEEDBACK`): a candidate that passes the host checks but would fail the leak or mutation bar is sent back to the model with the uncaught mutants listed.
- Settings: `TF_MAX_REPAIRS` (up to 4 attempts per task were used), `TF_N_TASKS`, `TF_PROPOSE_HINT`, `TF_SPEC_FILE`, `TF_OUT`, `TF_CACHE_SALT`.

## Known limits

- Yield is low: the generator models often copy source inexactly, write tests that fail against their own change, or write tests that already pass before it. The gates catch all of these, so nothing broken is shipped, but most candidates are dropped.
- Mutation testing only covers lines the patch adds; a one-line patch has no mutants and is rejected.
- Clarity and difficulty were not measured.
