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
all: .venv
	$(PY) -m taskfactory run

# Same without the Docker/Harbor step (shows "not run" for nop/oracle in the report).
all-no-docker: .venv
	$(PY) -m taskfactory run --no-docker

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
	$(PY) tests_smoke/smoke.py && $(PY) tests_smoke/repo_switch.py
