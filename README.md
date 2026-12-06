# Tesseract

An automated task factory for the Innodata AI Hackathon, Track 1 (Coding Task Factory).
It reads a pinned commit of `pallets/click`, proposes new features, writes a task for each one, throws out
candidates that fail checks, and measures how good the surviving tasks are. Output is Harbor 0.25.x task packages.

Base commit: click release tag `8.5.1` (the full 40-character hash is written into every `task.toml` as `base_commit`).

## Run it

```bash
python3 --version              # 3.12 or newer
make setup                     # installs harbor 0.25.x, checks Docker
# Generator used for our submission: Groq API, model openai/gpt-oss-120b (OpenAI-compatible endpoint)
export TF_PROVIDER=openai
export TF_BASE_URL=https://api.groq.com/openai/v1
export TF_MODEL=openai/gpt-oss-120b
export OPENAI_API_KEY="$GROQ_API_KEY"   # the Groq key goes in this variable. Keys are read from the environment only.
# Optional: TF_MIN_INTERVAL=3 (seconds between calls, for rate limits), TF_REASONING_EFFORT=medium
# Anthropic also works: TF_PROVIDER=anthropic, TF_MODEL=<model>, ANTHROPIC_API_KEY=...
# Optional extras: export TF_CLARITY=1  TF_WEAK_MODEL=<weak model>  TF_STRONG_MODEL=<strong model>
make all                       # 5 tasks in out/tasks/, logs in out/logs/, report in out/reports/REPORT.md
```

Every model response is saved in `cache/`. With the same prompts the pipeline replays the cache, so a judge can
re-run `make all` without a key and get the same tasks. `TF_REFRESH=1` forces new model calls.

## What the pipeline does

1. `repo.py`: clone click, check out the tag, record the 40-char hash, list the public API.
2. `propose.py`: the model proposes candidate features. The duplicate check greps every new identifier in the pinned tree
   and in upstream `main`; a candidate whose name already exists is dropped. Five are kept, with different categories
   and different source files.
3. `generate.py`: the model writes `instruction.md`, search/replace edits to `src/click/`, and a pytest file.
   `git` makes the real patch from the edits. A candidate that fails a check is sent back with the error (up to 2 repairs),
   then dropped. Nothing is edited by hand.
4. `localcheck.py`: host pre-check. The new tests must fail before the change and pass after it, and the existing
   2434 tests that pass at the base commit must still pass.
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

Generator model: Groq API, `openai/gpt-oss-120b` (OpenAI-compatible endpoint). It proposes the features and writes the
instruction, reference change and tests; the provider and model are recorded in every `cache/*.json` response.
Rate limits (HTTP 429) are retried with backoff. Reasoning text is stripped from answers before parsing.
Solver steps, if enabled, use the models named in `TF_CLARITY_MODEL`, `TF_WEAK_MODEL` and `TF_STRONG_MODEL`; their names are recorded in the report. No other AI model is used inside the pipeline. The pipeline code itself was written with the help of an AI assistant
(Instinct) and a local Claude Code session, which is declared here too.
Tools: Python standard library, git, pytest, Docker, Harbor 0.25.x.
Tasks were also pre-checked on the host before Docker; Docker results are the official validation.

## Layout

```
taskfactory/   the pipeline (solver.py, clarity.py, difficulty.py are the optional solver steps)
cache/         recorded model responses
out/tasks/     generated Harbor task packages
out/logs/      harbor nop and oracle logs
out/reports/   report cards and REPORT.md
tests_smoke/   machinery self-test with a scripted model
```
