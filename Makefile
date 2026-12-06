# Tesseract. Needs Python 3.12+, git, Docker (running), Harbor 0.25.x and a model API key for a fresh run.
PY ?= python3
# Host pre-checks must see the same pytest and click as the Docker image (latest pytest, click 8.5.1), or test ids differ.
export TF_PYTHON ?= $(CURDIR)/.venv/bin/python
# TF_REPO picks the target repository (default repos/click.toml); its host_deps go into .venv.
.venv:
	$(PY) -m venv .venv && .venv/bin/pip install -q $$($(PY) -c "from taskfactory import config; print(config.REPO['host_deps'])")

setup:
	$(PY) -m pip install "harbor==0.25.*"
	docker info > /dev/null && harbor --version

# Full pipeline: pin click, propose features, generate, pre-check, package, mutate, validate in Docker, report.
# With no model key set, `make all` replays the recorded model answers (replay/answers) through the same gates instead.
all: .venv
	@if [ -z "$$OPENAI_API_KEY$$ANTHROPIC_API_KEY" ]; then $(MAKE) --no-print-directory replay; else $(PY) -m taskfactory run; fi

# Keyless: the recorded answer for each shipped task goes through the real gates (host pre-check, leak, mutation, Docker nop/oracle).
# Output goes to out_replay/ so the shipped tasks in out/ and runs/ are untouched.
replay: .venv
	TF_SPEC_FILE=$(CURDIR)/replay/specs.json TF_ANSWERS_DIR=$(CURDIR)/replay/answers TF_PRUNE_EARLY=1 TF_REPAIR_V2=1 \
	TF_OUT=$(CURDIR)/out_replay $(PY) -m taskfactory run

# Same without the Docker/Harbor step (shows "not run" for nop/oracle in the report).
all-no-docker: .venv
	$(PY) -m taskfactory run --no-docker

# One task, one score: the reference solution of completion_item_hidden through Harbor in Docker. Prints the reward (expected 1.0).
# Needs Docker and `make setup` once. The first run also builds the task image (it clones click), which takes longer.
JUDGE_TASK ?= runs/out_mv2/tasks/completion_item_hidden
judge:
	@rm -rf /tmp/tesseract-judge && harbor run -p $(JUDGE_TASK) -a oracle -k 1 -o /tmp/tesseract-judge --no-delete -y > /dev/null 2>&1; \
	echo "oracle reward for $(JUDGE_TASK): $$(cat $$(find /tmp/tesseract-judge -name reward.txt | head -1))"

# Re-run only the official nop/oracle validation on tasks already in out/tasks.
validate:
	$(PY) -m taskfactory validate

# Official nop/oracle validation for ONE task: make validate-one TASK=out/tasks/<task_id>   (or just the id)
validate-one:
	@test -n "$(TASK)" || (echo "usage: make validate-one TASK=out/tasks/<task_id>"; exit 2)
	$(PY) -m taskfactory validate --task $(TASK)

# Rebuild the report from the cache plus saved Docker results (out/reports/docker_<task>.json)
report: .venv
	$(PY) -m taskfactory run --no-docker

# Lint (ruff, settings in pyproject.toml)
lint: .venv
	.venv/bin/pip install -q ruff && .venv/bin/ruff check taskfactory tests_smoke

# Machinery self-test with a scripted model (no API key, no Docker). Needs pytest installed: pip install pytest click
selftest: .venv
	$(PY) tests_smoke/smoke.py && $(PY) tests_smoke/repo_switch.py && $(PY) tests_smoke/unit.py
