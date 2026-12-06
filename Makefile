# Tesseract. Needs Python 3.12+, git, Docker (running), Harbor 0.25.x and a model API key for a fresh run.
PY ?= python3

setup:
	$(PY) -m pip install "harbor==0.25.*"
	docker info > /dev/null && harbor --version

# Full pipeline: pin click, propose features, generate, pre-check, package, mutate, validate in Docker, report.
all:
	$(PY) -m taskfactory run

# Same without the Docker/Harbor step (shows "not run" for nop/oracle in the report).
all-no-docker:
	$(PY) -m taskfactory run --no-docker

# Re-run only the official nop/oracle validation on tasks already in out/tasks.
validate:
	$(PY) -m taskfactory validate

# Machinery self-test with a scripted model (no API key, no Docker). Needs pytest installed: pip install pytest click
selftest:
	$(PY) tests_smoke/smoke.py
