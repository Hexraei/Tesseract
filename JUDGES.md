# Judge guide

**Judge path (one command, one task, one score):** `make judge` runs the oracle on `completion_item_hidden` in Harbor and prints `oracle reward ...: 1.0`.
It took 32 s here with the Docker image already built, and 78 s cold (all task images, the build cache and the Python base image removed first, so it pulled and built everything; a second generation job was running on the same machine; one run, so treat it as a rough figure). Needs Docker and Harbor 0.25.x (`make setup`).

**Platform:** run this on Linux, macOS or WSL. Native Windows is not supported for the keyless replay (the existing-tests list comes from click's own suite on the host and differs on Windows).

**What this is:** a pipeline that turns one pinned repository (pallets/click 8.5.1) into Harbor task packages, each checked by five gates.
**Result:** 14 tasks pass every gate, in 7 categories (`REPORT.md`; per-task table in `README.md`; every task's folder is listed in `REPORT.md` and `runs/README.md`). Twenty-one wrong-solution variants per task all scored 0.0 (294 of 294). The older six are in `out/tasks/` and `runs/out_*/tasks/`, the rest in `runs/out_q2` to `runs/out_q5e`; `runs/out_*` also hold every other run and are kept as evidence.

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

With a model key (see "Run it" in the README) it runs the whole factory. With no key it replays the recorded answers for all 14 shipped tasks (`replay/answers/`, specs in `replay/specs.json`) through the same gates (`make replay`, output in `out_replay/`). The rebuilt patches matched the shipped ones byte for byte when each entry was added. This shows the gates and packaging repeat; it does not show a model would write the same tasks again.

## Where things are

| Path | What |
|---|---|
| `taskfactory/` | the pipeline (about 1,700 lines of Python) |
| `repos/click.toml` | the target repository, one settings file (`TF_REPO` switches it; only click was run end to end) |
| `REPORT.md`, `REPORT_tamper.json` | every candidate, every gate result, tamper results |
| `cache/` | every recorded model answer |
| `run_logs/`, `runs/` | logs and output of every run, including failures |
