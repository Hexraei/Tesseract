# Judge guide

**Judge path (one command, one task, one score):** `make judge` runs the oracle on `completion_item_hidden` in Harbor and prints `oracle reward ...: 1.0`.
It took 32 s here with the Docker image already built, and 78 s cold (all task images, the build cache and the Python base image removed first, so it pulled and built everything; a second generation job was running on the same machine; one run, so treat it as a rough figure). Needs Docker and Harbor 0.25.x (`make setup`).

**What this is:** a pipeline that turns one pinned repository (pallets/click 8.5.1) into Harbor task packages, each checked by five gates.
**Result:** 15 tasks pass every gate, in 8 categories (`REPORT.md`; per-task table in `README.md`; every task's folder is listed in `REPORT.md` and `runs/README.md`). Twelve wrong-solution variants per task all scored 0.0 (180 of 180). The older six are in `out/tasks/` and `runs/out_*/tasks/`, the rest in `runs/out_q2` to `runs/out_q5d`; `runs/out_*` also hold every other run and are kept as evidence.

## Check one task (needs Docker and `pip install "harbor==0.25.*"`)

```bash
harbor run -p runs/out_mv2/tasks/completion_item_hidden -a nop    -k 1 -o /tmp/nop    --no-delete -y   # reward 0.0
harbor run -p runs/out_mv2/tasks/completion_item_hidden -a oracle -k 1 -o /tmp/oracle --no-delete -y   # reward 1.0
```

The same check runs in CI (`.github/workflows/ci.yml`, badge in the README).

## Check the machinery without a key or Docker

```bash
make selftest      # scripted fake model; expects "repo switch ok: itsdangerous 2.2.0 src/itsdangerous"
make lint          # ruff
```

## What a fresh `make all` does

With a model key (see "Run it" in the README) it runs the whole factory. With no key it replays the recorded answers for the **first 6** shipped tasks (`dynamic_shell_completion`, `typed_context_object`, `enum_param_type`, `completion_item_hidden`,
`custom_help_sections`, `runner_assert_exit_code_helper`) through the same gates (`make replay`, output in `out_replay/`). The rebuilt patches are byte-identical to the shipped ones. Tasks 7 to 15 have no replay entry.

## Where things are

| Path | What |
|---|---|
| `taskfactory/` | the pipeline (about 1,400 lines of Python) |
| `repos/click.toml` | the target repository, one settings file (`TF_REPO` switches it; only click was run end to end) |
| `REPORT.md`, `REPORT_tamper.json` | every candidate, every gate result, tamper results |
| `cache/` | every recorded model answer |
| `run_logs/`, `runs/` | logs and output of every run, including failures |
