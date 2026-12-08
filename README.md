# Tesseract

[![ci](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml/badge.svg)](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml)

**Judge path (one command, one task, one score):** `make judge` runs the oracle on `completion_item_hidden` in Harbor and prints `oracle reward ...: 1.0`.
It took 32 s here with the Docker image already built, and 78 s cold (all task images, the build cache and the Python base image removed first, so it pulled and built everything; a second generation job was running on the same machine; one run, so treat it as a rough figure). Needs Docker and Harbor 0.25.x (`make setup`).

## About

Tesseract is a reusable factory that turns a pinned Python repository into verified feature-development tasks for
evaluating AI coding agents. A model proposes features and writes each task (instruction, reference patch, tests);
the factory keeps a task only if it passes five gates: duplicate check, fail-before/pass-after with no existing test
broken, leak check, mutation testing (at least 70% of injected bugs caught) and Harbor `nop` 0.0 / `oracle` 1.0 three
times in Docker. Every model answer is recorded in `cache/`. Team Olympus, Innodata AI
Hackathon, Track 1.

An automated task factory for the Innodata AI Hackathon, Track 1 (Coding Task Factory).
It reads a pinned commit of `pallets/click`, proposes new features, writes a task for each one, throws out
candidates that fail checks, and measures how good the surviving tasks are. Output is Harbor 0.25.x task packages.

Base commit: click release tag `8.5.1` (the full 40-character hash is written into every `task.toml` as `base_commit`).

The target repository is one settings file, `repos/click.toml` (URL, tag, licence, source folder, test tools, feature
categories, host test dependencies). To use another repository, write a file like `repos/itsdangerous.toml` and run
with `TF_REPO=repos/<name>.toml`; no code names the repository. `make selftest` checks that switching changes every
prompt and setting. Only click was run end to end in this submission.

## Run it

```bash
python3 --version              # 3.12 or newer
make setup                     # installs harbor 0.25.x, checks Docker
# Models used for our submitted tasks (see REPORT.md for which model wrote which task):
#   nvidia/nemotron-3-ultra-550b-a55b on NVIDIA NIM, and gemini-3.5-flash on Google AI Studio.
# Both are called through the OpenAI-compatible chat endpoint. Keys are read from the environment only.
export TF_PROVIDER=openai
export TF_BASE_URL=https://integrate.api.nvidia.com/v1          # NVIDIA NIM
export TF_MODEL=nvidia/nemotron-3-ultra-550b-a55b
export OPENAI_API_KEY="$NVIDIA_API_KEY"                          # the NIM key goes in this variable
# For Gemini instead: TF_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai  TF_MODEL=gemini-3.5-flash
#                     OPENAI_API_KEY="$GEMINI_API_KEY"   (free tier: we rotated 6 keys, quota is about 20 requests per model per day)
# Optional: TF_MIN_INTERVAL=3 (seconds between calls), TF_MAX_REPAIRS=3 (4 attempts per task, as used for our runs), TF_CACHE_SALT=<text> to force fresh calls
# Anthropic also works: TF_PROVIDER=anthropic, TF_MODEL=<model>, ANTHROPIC_API_KEY=...
# Optional extras: export TF_CLARITY=1  TF_WEAK_MODEL=<weak model>  TF_STRONG_MODEL=<strong model>
make all                       # tasks in out/tasks/ (or $TF_OUT/tasks/), logs in out/logs/, report in out/reports/REPORT.md
```

Every model response is saved in `cache/` and reused when the same prompt is sent again (`TF_REFRESH=1` forces new model calls).

**No key needed.** With no model key set, `make all` replays the recorded answer behind each of the **first 6** shipped tasks (`replay/answers/`, specs in
`replay/specs.json`: `dynamic_shell_completion`, `typed_context_object`, `enum_param_type`, `completion_item_hidden`, `custom_help_sections`,
`runner_assert_exit_code_helper`) through the same gates: host pre-check, leak check, mutation testing and Harbor nop/oracle in Docker. Output goes to `out_replay/`.
Run on this repo, all 6 recorded answers were accepted and every rebuilt patch is byte-identical to the shipped one. **Tasks 7 to 15 are not covered by the replay**
(their answers are in `cache/` and `runs/*/attempts/`, but no replay entry was built for them). This replays the
model's answers; it does not call a model, so it shows the gates and the packaging are repeatable, not that a model would write the same tasks again.

## What the pipeline does

1. `repo.py`: clone click, check out the tag, record the 40-char hash, list the public API.
2. `propose.py`: the model proposes candidate features. The duplicate check greps every new identifier in the pinned tree
   and in upstream `main`; a candidate whose name already exists is dropped. Up to TF_N_TASKS are kept, with different categories
   and different source files.
3. `generate.py`: the model writes `instruction.md`, search/replace edits to `src/click/`, and a pytest file.
   `git` makes the real patch from the edits. A candidate that fails a check is sent back with the error (`TF_MAX_REPAIRS` repairs, default 2; our runs used 3,
   so up to 4 attempts), then dropped. Nothing is edited by hand.
4. `localcheck.py`: host pre-check. The new tests must fail before the change and pass after it, and the existing
   2428 tests that pass at the base commit must still pass.
5. `package.py`: writes the Harbor package: `instruction.md`, `task.toml`, `environment/Dockerfile`,
   `solution/` (patch plus `solve.sh`), `tests/` (feature tests, `fail_to_pass.json`, `pass_to_pass.json`, runner).
6. `mutate.py`: puts small deliberate bugs into the lines the patch added and checks that the feature tests fail.
   The kill rate goes into the report card as measured.
7. `checks.py`: leak check (instruction.md must not contain the solution) and a variation score
   (distance between tasks on files touched, category, new identifiers and test-name words).
8. `validate.py`: the organisers' commands in Docker, `harbor run -p <task> -a nop -k 1 -o <out> --no-delete -y`
   (reward must be 0.0) and the same with `-a oracle` (1.0), the oracle run three times to catch flaky tasks.
9. Optional solver steps, off by default and shown as "not run" in the report unless enabled:
   - `clarity.py` (`TF_CLARITY=1`): a second model gets only `instruction.md` and a source excerpt of the module to change
     (never the tests or the reference patch) and writes the change. Its change is scored with the same reward rule as the
     verifier. A score of 1.0 means the instruction was enough to write a passing change. `TF_CLARITY_MODEL` picks the solver
     model (default: the generator model), `TF_CLARITY_RUNS` the number of attempts.
   - `difficulty.py` (`TF_WEAK_MODEL` and `TF_STRONG_MODEL` set, `TF_DIFFICULTY_RUNS`, default 2): both models solve
     the task from the instruction only. Tag: weak model passes at least half the runs = easy; else strong model does =
     medium; else hard. These thresholds are our proposal, and the tag rests on only a few runs.
   Limit, stated openly: the solver is handed an excerpt of the file(s) the reference patch touches instead of exploring the
   repo with a shell, so this measures instruction clarity, not repo search skill.
10. `report.py`: a report card per task (`out/reports/<task>.json`) and `out/reports/REPORT.md`. A check that did not run is
   printed as "not run", never as a pass.

Reward rule in `tests/run_tests.py` (from the participant guide): any regression failure gives 0.0, all feature
tests passing gives 1.0, otherwise the share of feature tests that pass.

## Single task, and rebuilding the report

```bash
make validate-one TASK=out/tasks/<task_id>   # official nop + oracle (x3) for one task, saved to out/reports/docker_<task_id>.json
make report                                  # rebuild REPORT.md from the cache plus saved Docker results
```

## Tools and models used (declared as the guide requires)

AI models used inside the pipeline, as recorded in the `model` field of every `cache/*.json` answer:
- `nvidia/nemotron-3-ultra-550b-a55b` on NVIDIA NIM: proposes features, writes tasks and repairs.
- `gemini-3.5-flash` on Google AI Studio: proposes features, writes tasks and repairs. `gemini-3.5-flash-lite` was tried too and produced no accepted task.
  Free-tier quota ran out several times, so we rotated 6 keys from separate projects.
- `minimaxai/minimax-m3.1-flash` on NVIDIA NIM, with reasoning turned off (`TF_REASONING_EFFORT=none`; with reasoning on it used the whole token budget thinking): proposes features, writes tasks and repairs.
- Tried and not used for any result: `moonshotai/kimi-k3.1-pro` (NIM timeouts, aborted) and Groq `openai/gpt-oss-120b` (8000 tokens per minute is too small for our prompts).
- Clarity solver and difficulty tag (`clarity.py`, `difficulty.py`): run on all 18 tasks with `python -m taskfactory measure` (results below).

Rate limits (HTTP 429) are retried with backoff. Reasoning text is stripped from answers before parsing.

Result: **18 generated tasks** pass every gate (leak check, mutation kill rate of at least 0.70, Harbor nop 0.0, oracle 1.0 three times, 12 of 12 tamper variants at 0.0):
`Task`, `dynamic_shell_completion`, `typed_context_object`, `enum_param_type`, `completion_item_hidden`, `custom_help_sections`, `runner_assert_exit_code_helper`, `style_hyperlink`, `option_aliases`, `regex_param_type`, `help_options_ordering`, `format_file_size`, `deprecated_command_decorator`, `hinted_click_exception`, `case_insensitive_choice_type`, `option_default_factory`, `get_cache_dir_helper`, `normalize_output_for_testing_helper`, `split_option_args_helper`. They cover 8 categories (variation: minimum pair distance 0.593, mean 0.932). Many other candidates were dropped by the gates; each one is listed with its reason in `REPORT.md`
(11 passed Harbor but failed our own leak, mutation, variation or clarity check; 42 more never passed). The validated packages sit in `out/tasks/` and `runs/out_*/tasks/`; `runs/README.md` maps every task to its folder, and `REPORT.md` lists every task with its path.
One of the 11, `truncate_text_helper`, was dropped after a clarity review: its instruction does not tell the solver to import `unicodedata` inside the function, and a module-level import breaks click's own `test_light_imports`, so a solver following the text as written scores 0.0. We did not edit the task; the evidence stays in `runs/out_q5e`.

### Results per task

| Task | Category | Mutation killed | nop | oracle (3 runs) | Weak solver | Strong solver | Difficulty | Tamper blocked |
|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell completion | 8/8 | 0.0 | 1.0, 1.0, 1.0 | 0.42 (n=3) | 0.00 (n=3) | hard | 12/12 |
| typed_context_object | context feature | 9/11 | 0.0 | 1.0, 1.0, 1.0 | 0.75 (n=3) | 0.25 (n=3) | hard | 12/12 |
| enum_param_type | parameter type | 8/10 | 0.0 | 1.0, 1.0, 1.0 | 0.67 (n=3) | 0.00 (n=3) | easy | 12/12 |
| completion_item_hidden | shell completion | 7/7 | 0.0 | 1.0, 1.0, 1.0 | 0.56 (n=3) | 1.00 (n=3) | medium | 12/12 |
| custom_help_sections | help formatting | 4/5 | 0.0 | 1.0, 1.0, 1.0 | 0.89 (n=3) | 0.00 (n=3) | easy | 12/12 |
| runner_assert_exit_code_helper | testing utils | 9/9 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 12/12 |
| style_hyperlink | termui feature | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.67 (n=3) | 0.29 (n=3) | hard | 12/12 |
| option_aliases | option behavior | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 12/12 |
| regex_param_type | parameter type | 11/12 | 0.0 | 1.0, 1.0, 1.0 | 0.59 (n=3) | 0.00 (n=3) | hard | 12/12 |
| help_options_ordering | help formatting | 9/12 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 12/12 |
| format_file_size | parameter type | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.62 (n=3) | 0.67 (n=3) | medium | 12/12 |
| deprecated_command_decorator | decorator api | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 0.50 (n=3) | 0.00 (n=3) | hard | 12/12 |
| hinted_click_exception | help formatting | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.92 (n=3) | 0.00 (n=3) | hard | 12/12 |
| case_insensitive_choice_type | parameter type | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 0.12 (n=3) | 0.21 (n=3) | hard | 12/12 |
| option_default_factory | option behavior | 3/3 | 0.0 | 1.0, 1.0, 1.0 | 0.00 (n=3) | 0.00 (n=3) | hard | 12/12 |
| get_cache_dir_helper | context feature | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.22 (n=3) | 0.00 (n=3) | hard | 12/12 |
| normalize_output_for_testing_helper | testing utils | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 (n=3) | 0.00 (n=3) | easy | 12/12 |
| split_option_args_helper | option behavior | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 (n=3) | 0.33 (n=3) | easy | 12/12 |

![Solve rates and tamper results](docs/results.svg)

The table and chart are generated from the report cards (`python3 docs/make_table.py`, `python3 docs/make_chart.py`).
Weak solver = minimax-m3.1-flash, strong solver = nemotron-3-ultra. Each gets only `instruction.md` and a source excerpt (never the tests or the patch)
and edits a copy of click; the number is its mean reward over 3 runs under the Harbor rule (1.0 = all feature tests pass and nothing else breaks).
Difficulty tag by the thresholds in `difficulty.py`: weak passes half the runs = easy; else strong passes half = medium; else hard.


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

Caveats, in short:
- Three runs per model is a small sample; the tags are rough. Spread: four easy, two medium, twelve hard. `option_default_factory` has only 3 mutants (3 of 3 caught), a small sample.
- The strong solver (nemotron-3-ultra) scores below the weak one on most tasks. The notes show why: it often writes edits across two files, and one block is not read or
  does not apply, which leaves click unable to import. That happens even after one repair round. So this mostly measures its edit format, not that it is worse at the task.
- A 0.0 is not always "the instruction was unclear". Some solver runs wrote edits that did not apply, or left click unable to import
  (the `notes` in each report card say which). The solver now gets one repair round for edit-format slips. `runner_assert_exit_code_helper`
  is 0.0 for both solvers and mostly fails on edit format, so its "hard" tag is the least trustworthy one.
- Only two free models were usable; the others returned empty answers, errors or rate limits.
- Tamper: 12 wrong solutions per task (empty, package-breaking, test-rewriting, a conftest hook forcing every test to pass, a conftest printing forged PASSED lines, a sitecustomize hook, a root-level conftest hook,
  a pytest plugin installed into the environment, a sitecustomize hook written into site-packages, pytest's `__main__` replaced, pytest's reporting code edited, a hook that writes the reward file); all 216 scored 0.0 (design: `docs/DESIGN.md`).
  Holes found by attacking, each scored 1.0 before its fix, all fixed in the verifier of every shipped task (details in `REPORT.md`, "Red team: holes found and fixed"): a forcing conftest, a pytest plugin in the environment,
  a sitecustomize in site-packages, and a replaced `pytest/__main__.py` (found by a model attacker). The verifier now runs pytest from wheels mounted only at verify time.
  What is still not stopped: a solution running as root can replace the Python interpreter or system tools themselves; see `docs/DESIGN.md`.

Late in the run we reviewed the recorded generator answers (130 at that point; 181 in `cache/` now) to find why candidates failed (mostly SEARCH text copied inexactly, tests that already pass, edits to files the model was not shown). That review changed the prompts: function-replace and anchor edits are always offered, one edit pair per block, tests import new names inside the test function, and the repair prompt shows the real source of files the answer edited without seeing.
A second review found factory bugs and gaps, fixed in code (each listed in `REPORT.md`): anchor edits after a `def` line landed inside the function header; a file broken by an edit showed up to the model only as "collected 0 tests"; the repair prompt did not show the rejected answer; tests that already passed before the change sank otherwise good candidates (now removed automatically, at least 3 tests must remain); and mutation testing had no statement-deletion operator.

The pipeline code was written with the help of an AI assistant (Instinct) and a local Claude Code session, which is declared here too. No generated task was edited by hand.
Tools: Python standard library, git, pytest, Docker, Harbor 0.25.x.
Tasks were also pre-checked on the host before Docker; Docker results are the official validation.

## Layout

```
taskfactory/   the pipeline (solver.py, clarity.py, difficulty.py are the optional solver steps)
cache/         recorded model responses
out/           default output of `make all`: tasks/, logs/ (harbor nop and oracle), reports/ (cards, REPORT.md)
runs/out_*/    every other run, same layout (each run writes to its own TF_OUT folder); runs/README.md maps tasks to folders
replay/specs/  the spec (feature idea) behind each shipped task
JUDGES.md      how to check a task and what was and was not run
REPORT_tamper.json  tamper-run results (wrong solutions must score 0.0)
.github/       CI: lint, self-test and a Harbor check of one task
REPORT.md      final report across all runs: every candidate, every gate result, every rejection reason
run_logs/      logs of every run
tests_smoke/   machinery self-test with a scripted model
repos/         target repository settings (`TF_REPO`)
pyproject.toml project metadata and lint settings (`make lint`)
```
