# Tesseract

[![ci](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml/badge.svg)](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml)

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

**No key needed.** With no model key set, `make all` replays the recorded answer behind each of the 6 shipped tasks (`replay/answers/`, specs in
`replay/specs.json`) through the same gates: host pre-check, leak check, mutation testing and Harbor nop/oracle in Docker. Output goes to `out_replay/`.
Run on this repo, all 6 recorded answers were accepted and every rebuilt patch is byte-identical to the shipped one. This replays the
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
- Clarity solver and difficulty tag (`clarity.py`, `difficulty.py`): run on all 6 tasks with `python -m taskfactory measure` (results below).

Rate limits (HTTP 429) are retried with backoff. Reasoning text is stripped from answers before parsing.

Result: 6 generated tasks pass every gate (leak check, mutation kill rate of at least 0.70, Harbor nop 0.0, oracle 1.0 three times):
`dynamic_shell_completion`, `enum_param_type`, `typed_context_object`, `completion_item_hidden`, `custom_help_sections`, `runner_assert_exit_code_helper`. They cover 5 categories (variation: minimum pair distance 0.6, mean 0.942). Many other candidates were dropped by the gates; each one is listed with its reason in `REPORT.md`.
The validated packages are `out/tasks/dynamic_shell_completion`, `runs/out_b/tasks/typed_context_object`,
`runs/out_v/tasks/enum_param_type`, `runs/out_mv2/tasks/completion_item_hidden`, `runs/out_chs/tasks/custom_help_sections` and `runs/out_c5b/tasks/runner_assert_exit_code_helper` (`runs/README.md` maps every run folder).

### Results per task

| Task | Category | Mutation killed | nop | oracle (3 runs) | Blind solve (clarity) | Weak / strong solver | Difficulty | Tamper (5 wrong solutions) |
|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell completion | 8/8 | 0.0 | 1.0, 1.0, 1.0 | 0.125 | 0.375 / 0.125 | hard | 5/5 held |
| typed_context_object | context feature | 9/11 | 0.0 | 1.0, 1.0, 1.0 | 0.75 | 0.81 / 0.75 | hard | 5/5 held |
| enum_param_type | parameter type | 8/10 | 0.0 | 1.0, 1.0, 1.0 | 0.9 | 1.0 / 0.9 | easy | 5/5 held |
| completion_item_hidden | shell completion | 7/7 | 0.0 | 1.0, 1.0, 1.0 | 1.0 | 1.0 / 1.0 | easy | 5/5 held |
| custom_help_sections | help formatting | 4/5 | 0.0 | 1.0, 1.0, 1.0 | 0.5 | 1.0 / 0.5 | easy | 5/5 held |
| runner_assert_exit_code_helper | testing utils | 9/9 | 0.0 | 1.0, 1.0, 1.0 | 0.0 | 0.19 / 0.0 | hard | 5/5 held |

Blind solve: nemotron-3-ultra gets only `instruction.md` and an excerpt of the source (never the tests or the patch), 2 runs per task;
the number is its mean reward under the Harbor rule (1.0 = the feature tests all pass and nothing else breaks). Difficulty: the weak solver
is minimax-m3.1-flash, the strong one nemotron-3-ultra, 2 runs each, tag by the thresholds in `difficulty.py` (weak passes half the runs: easy; else
strong passes half: medium; else hard). Two runs per model is a rough label. Several 0.0 runs are solver mistakes, not unclear instructions: the
solver's edit did not match the real source text (`notes` in each report card). All of runner_assert_exit_code_helper's solver runs failed this way, so its
"hard" tag and 0.0 clarity say the solver could not apply an edit, not that the instruction is unclear. The
tamper runs apply five wrong solutions to each task (empty, package-breaking, test-rewriting, a conftest hook that forces every test to pass, and a conftest that prints forged PASSED lines); every one of the 30 scored 0.0 (design: `docs/DESIGN.md`). The conftest hook scored 1.0 against the first version of the verifier; the verifier now restores the tests and pytest settings from the base commit before it runs, and all six tasks were re-validated with it
(`REPORT_tamper.json`).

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
