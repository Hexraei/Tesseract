"""Step 5: write one Harbor task directory."""
import shutil
import subprocess
from pathlib import Path

from . import config
from .util import write, write_json

DOCKERFILE = """FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git less && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# {name} at the recorded base commit. History is dropped so the agent cannot read upstream's future.
RUN git clone -q {url} /app && git checkout -q {sha} && rm -rf .git \\
 && pip install --no-cache-dir -e . pytest \\
 && git init -q && git add -A && git -c user.name=base -c user.email=base@example.invalid commit -qm base
"""

TEST_SH = """#!/bin/bash
# Verifier. Copies the feature tests into the repo, runs the whole suite and writes the reward.
mkdir -p /logs/verifier
cd /app
cp /tests/test_feature_*.py tests/
python -S /tests/run_tests.py
"""

SOLVE_SH = """#!/bin/bash
# Reference solution: applies the patch to the repository at the base commit.
cd /app
git apply /solution/solution.patch
"""

TOML = """version = "1.0"

[metadata]
repository = "{url}"
base_commit = "{sha}"
base_tag = "{tag}"
license = "{license}"
task_id = "{tid}"
title = "{title}"
category = "{category}"
language = "python"
test_runner = "pytest"
author_name = "Tesseract task factory"
difficulty_explanation = "Feature task generated and validated automatically. Difficulty is measured, see the report card."
tags = ["{name}", "python", "feature-development", "{category}"]

[verifier]
timeout_sec = 900.0

[agent]
timeout_sec = 1800.0

[environment]
build_timeout_sec = 900.0
"""


def base_files(sha):
    """path -> git blob hash for every file of the base commit; run_tests.py restores steering files by these hashes."""
    out = subprocess.run(["git", "ls-tree", "-r", sha], cwd=config.WORK / "click", capture_output=True, text=True, check=True).stdout
    return {line.split("\t", 1)[1]: line.split()[2] for line in out.splitlines()}


def package(item, sha, p2p):
    spec, gen, chk = item["spec"], item["gen"], item["check"]
    tid = spec["id"]
    d = config.TASKS / tid
    shutil.rmtree(d, ignore_errors=True)
    write(d / "instruction.md", gen["instruction"])
    write(d / "task.toml", TOML.format(url=config.REPO_URL, sha=sha, tag=config.BASE_TAG, license=config.LICENSE, name=config.NAME,
                                       tid=tid, title=spec["title"].replace('"', "'"), category=spec["category"]))
    write(d / "environment" / "Dockerfile", DOCKERFILE.format(url=config.REPO_URL, sha=sha, name=config.NAME))
    write(d / "solution" / "solution.patch", chk["patch"])
    write(d / "solution" / "solve.sh", SOLVE_SH)
    write(d / "tests" / "test.sh", TEST_SH)
    write(d / "tests" / f"test_feature_{tid}.py", gen["test_file"])
    shutil.copy(Path(__file__).parent / "run_tests.py", d / "tests" / "run_tests.py")
    shutil.copytree(Path(__file__).parent / "vendor", d / "tests" / "vendor", dirs_exist_ok=True)   # pytest wheels, see run_tests.py
    write_json(d / "tests" / "base_files.json", base_files(sha))
    write_json(d / "tests" / "fail_to_pass.json", chk["fail_to_pass"])
    write_json(d / "tests" / "pass_to_pass.json", p2p)
    for f in ("solution/solve.sh", "tests/test.sh"):
        (d / f).chmod(0o755)
    return d
