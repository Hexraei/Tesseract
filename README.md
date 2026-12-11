# Tesseract

[![ci](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml/badge.svg)](https://github.com/Hexraei/Tesseract/actions/workflows/ci.yml)

Tesseract turns a pinned Python repository into verified feature-development tasks for evaluating AI coding agents.
A model proposes features and writes each task (instruction, reference patch, tests). A task ships only if it passes every gate.
Team Olympus, Innodata AI Hackathon, Track 1 (Coding Task Factory).

Target in this submission: `pallets/click` 8.5.1 (the full commit hash is written into every `task.toml` as `base_commit`). Output: Harbor 0.25.x task packages.

## Results

| | |
|---|---|
| Tasks that pass every gate | **14** |
| Categories | 7 (closest pair of tasks 0.593 apart, mean 0.932) |
| Harbor `nop` / `oracle` | 0.0 / 1.0 on all 14, oracle run 3 times each, identical |
| Tamper tests | **294 of 294** wrong solutions scored 0.0 (21 variants x 14 tasks) |
| Mutation kill rate | at least 70% required, 3 to 12 injected bugs per task (per-task table below) |
| Existing click tests that must keep passing | 2,428 |
| Candidates tried and dropped | 57 of 71 candidate ids (15 passed Harbor but failed our own leak, mutation, variation, clarity or fairness check) |

A live results page is at https://hexraei.github.io/Tesseract/ (source `docs/index.html` rebuilt by `python3 docs/make_page.py`). Every dropped candidate and its reason is listed in `REPORT.md`. Nothing generated was edited by hand.

## Check it in one command

```bash
make setup     # needs Python 3.12+, Docker, Harbor 0.25.x
make judge     # oracle on completion_item_hidden, prints: oracle reward ...: 1.0
```

32 s with the image built, 78 s cold (one run, rough figure). More in `JUDGES.md`.

Run the judge path on Linux, macOS or WSL. On native Windows a keyless replay does not give a valid Docker result: the existing-tests list is built from click's own suite on the host, and that list differs on Windows (Windows-only tests it cannot find in the Linux image).

No model key is needed to re-run the gates: with no key set, `make all` replays the recorded model answer behind each shipped task (`replay/answers/`, specs in `replay/specs.json`) through the same host pre-check, leak check, mutation testing and Harbor nop/oracle. Output goes to `out_replay/`.
This replays recorded answers, so it shows the gates and packaging repeat. It does not show a model would write the same tasks again.
Replay covers all 14 shipped tasks. The rebuilt patches were compared with the shipped ones when each replay entry was added, and matched byte for byte.

## The five gates

| Gate | What it checks |
|---|---|
| Duplicate | Every new identifier is searched in the pinned tree and in upstream `main`. A name that already exists is dropped. |
| Fail before, pass after | New tests fail on the base commit and pass with the reference patch. All 2,428 existing tests still pass. |
| Leak | `instruction.md` contains no diff and no lines copied from the reference patch. |
| Mutation | Small bugs (flipped comparisons, changed constants and returns, deleted statements and calls) are injected into the lines the patch adds. At least 70% must make a feature test fail. |
| Harbor in Docker | `nop` scores 0.0. `oracle` scores 1.0 three times in a row. |

Tasks are also compared with each other on files touched, category, new names and test words. The closest pair must be at least 0.5 apart.

Reward rule (from the participant guide, in `tests/run_tests.py`): any regression gives 0.0, all feature tests passing gives 1.0, otherwise the share of feature tests that pass.

## Tasks

| Task | Category | Mutation killed | nop | oracle (3 runs) | Weak solver | Strong solver | Difficulty | Tamper blocked |
|---|---|---|---|---|---|---|---|---|
| dynamic_shell_completion | shell completion | 8/8 | 0.0 | 1.0, 1.0, 1.0 | 0.42 | 0.00 | hard | 15/15 |
| enum_param_type | parameter type | 8/10 | 0.0 | 1.0, 1.0, 1.0 | 0.67 | 0.00 | easy | 15/15 |
| completion_item_hidden | shell completion | 7/7 | 0.0 | 1.0, 1.0, 1.0 | 0.56 | 1.00 | medium | 15/15 |
| custom_help_sections | help formatting | 4/5 | 0.0 | 1.0, 1.0, 1.0 | 0.89 | 0.00 | easy | 15/15 |
| style_hyperlink | termui feature | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.67 | 0.29 | hard | 15/15 |
| option_aliases | option behavior | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.00 | 0.00 | hard | 15/15 |
| regex_param_type | parameter type | 11/12 | 0.0 | 1.0, 1.0, 1.0 | 0.59 | 0.00 | hard | 15/15 |
| help_options_ordering | help formatting | 9/12 | 0.0 | 1.0, 1.0, 1.0 | 0.00 | 0.00 | hard | 15/15 |
| format_file_size | parameter type | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 0.62 | 0.67 | medium | 15/15 |
| deprecated_command_decorator | decorator api | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 0.50 | 0.00 | hard | 15/15 |
| hinted_click_exception | help formatting | 5/5 | 0.0 | 1.0, 1.0, 1.0 | 0.92 | 0.00 | hard | 15/15 |
| option_default_factory | option behavior | 3/3 | 0.0 | 1.0, 1.0, 1.0 | 0.00 | 0.00 | hard | 15/15 |
| normalize_output_for_testing_helper | testing utils | 10/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 | 0.00 | easy | 15/15 |
| split_option_args_helper | option behavior | 12/12 | 0.0 | 1.0, 1.0, 1.0 | 1.00 | 0.33 | easy | 15/15 |

![Solve rates and tamper results](docs/results.svg)

Solver columns are the mean reward over 3 blind runs. The weak solver (minimax-m3.1-flash) and the strong solver (nemotron-3-ultra) each see only `instruction.md` and a source excerpt, never the tests or the patch.
Difficulty: easy if the weak solver passes at least half the runs, else medium if the strong one does, else hard (`taskfactory/difficulty.py`).
The table and chart are generated by `docs/make_table.py` and `docs/make_chart.py`. Folder of each task: `runs/README.md`.

Read these numbers with care:
- Three runs per model is a small sample, so difficulty tags are rough.
- The strong solver often scores below the weak one. Its edits across two files sometimes fail to apply and leave click unable to import, so this partly measures edit format.
- `option_default_factory` has only 3 mutants, so its 3/3 says little.
- The solver gets an excerpt of the files the patch touches. It measures instruction clarity, not repository search.

## Why the score is hard to fake

The reward comes from tests the solver never writes, and the verifier restores them before it runs.

- The task image has click at the base commit with git history removed. It holds no feature tests, no `fail_to_pass.json` and no solution. Harbor mounts `/tests` and `/solution` only at verify time.
- The verifier restores `tests/`, pytest settings and every `conftest.py` from the base commit, deletes stray `conftest.py`, `sitecustomize.py`, `usercustomize.py` and `.pth` files, then copies the feature tests back in.
- pytest runs from wheels mounted only at verify time, with `python -S`, so no site hook or edited pytest in site-packages is read.
- Twenty-one wrong solutions run against every task: empty, package-breaking, rewritten tests, forcing and forged-output conftest hooks, sitecustomize hooks, a pytest plugin in the environment, a replaced `pytest/__main__.py`, edited pytest reporting code, a committed conftest, a `pytest.py` shadowing pytest, a correct patch that also asks for a stack frame, a hook that writes the reward file, a clean filter in the repo's own git config, a compiled-only module, a zip on `sys.path`, a line copied from the base file, a test read from a child process and a test read through a symlink. All 294 runs scored 0.0 (`REPORT_tamper.json`).
- Thirteen of those twenty-one each scored 1.0 against an earlier verifier: seven found by attacking it earlier, six from the four holes an automated review reported against the guard, including one written by a model. All are fixed. Details: `REPORT.md` ("Red team") and `docs/DESIGN.md`.

Not stopped: a solution running as root can replace the Python interpreter or system tools. See `docs/DESIGN.md`.

## Pipeline

1. `repo.py` clones click, checks out the tag, records the 40-character hash and lists the public API.
2. `propose.py` asks the model for candidate features and runs the duplicate check. Candidates differ in category and source file.
3. `generate.py` has the model write `instruction.md`, search/replace edits to `src/click/` and a pytest file. `git` builds the real patch. A failing candidate goes back with the error, up to 3 repairs (our runs), then it is dropped.
4. `localcheck.py` is the host pre-check.
5. `package.py` writes the Harbor package: `instruction.md`, `task.toml`, `environment/Dockerfile`, `solution/`, `tests/`.
6. `mutate.py` injects bugs and records the kill rate.
7. `checks.py` runs the leak check and the variation score.
8. `validate.py` runs `harbor run -a nop` and `-a oracle` (three times) in Docker.
9. Optional (`TF_CLARITY=1`, `TF_WEAK_MODEL`, `TF_STRONG_MODEL`): `clarity.py` and `difficulty.py` have a blind solver attempt each task.
10. `report.py` writes a card per task and `out/reports/REPORT.md`. A check that did not run is printed as "not run", never as a pass.

## Run it

```bash
python3 --version              # 3.12 or newer
make setup                     # installs harbor 0.25.x, checks Docker
export TF_PROVIDER=openai
export TF_BASE_URL=https://integrate.api.nvidia.com/v1          # NVIDIA NIM
export TF_MODEL=nvidia/nemotron-3-ultra-550b-a55b
export OPENAI_API_KEY="$NVIDIA_API_KEY"
make all                       # tasks in out/tasks/, logs in out/logs/, report in out/reports/REPORT.md
```

For Gemini use `TF_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`, `TF_MODEL=gemini-3.5-flash` and `OPENAI_API_KEY="$GEMINI_API_KEY"`. Anthropic works with `TF_PROVIDER=anthropic`, `TF_MODEL=<model>` and `ANTHROPIC_API_KEY`.
Keys are read from the environment only. Other settings: `TF_MIN_INTERVAL` (seconds between calls), `TF_MAX_REPAIRS`, `TF_CACHE_SALT`, `TF_REFRESH=1` (force new model calls). Every model response is saved in `cache/` and reused for the same prompt.

One task, or just the report:

```bash
make validate-one TASK=out/tasks/<task_id>   # nop + oracle x3, saved to out/reports/docker_<task_id>.json
make report                                  # rebuild REPORT.md from the cache and saved Docker results
```

Other repositories: the target is one settings file, `repos/click.toml` (URL, tag, licence, source folder, test tools, categories, host dependencies). Write `repos/<name>.toml` and run with `TF_REPO=repos/<name>.toml`. `make selftest` checks that switching changes every prompt and setting. Only click was run end to end.

## Models and tools

Recorded in the `model` field of every `cache/*.json` answer; 774 model calls in total (425 generation, 256 solver, 17 proposal, 58 red team).

- `nvidia/nemotron-3-ultra-550b-a55b` (NVIDIA NIM): proposes features, writes tasks, repairs.
- `gemini-3.5-flash` (Google AI Studio): same roles. Free-tier quota ran out several times, so 6 keys from separate projects were rotated.
- `minimaxai/minimax-m3.1-flash` (NVIDIA NIM, reasoning off): same roles, and the weak solver.
- Tried, no result used: `moonshotai/kimi-k3.1-pro` (timeouts) and Groq `openai/gpt-oss-120b` (token limit too small).

Tools: Python standard library, git, pytest, Docker, Harbor 0.25.x. The pipeline code was written with an AI assistant and a local Claude Code session, as the guide asks us to declare. No generated task was edited by hand.

## Layout

```
taskfactory/   the pipeline (about 1,700 lines of Python)
repos/         target repository settings (TF_REPO)
replay/        recorded answers and specs behind each shipped task
cache/         every recorded model answer
out/, runs/    outputs of every run, including failures; runs/README.md maps tasks to folders
docs/          design notes, table, chart and results page scripts (index.html), audits, seal check
REPORT.md      every candidate, every gate result, every rejection reason
REPORT_tamper.json  tamper results
JUDGES.md      how to check a task
tests_smoke/   self-test with a scripted model
.github/       CI: lint, self-test, Harbor check of one task
```
