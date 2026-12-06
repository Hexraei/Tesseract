"""Settings. Everything the pipeline depends on is here, so a run is repeatable."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/pallets/click.git"
BASE_TAG = "8.5.1"            # release tag used as the starting commit
LICENSE = "BSD-3-Clause"      # click's license (from its pyproject.toml)
N_TASKS = int(os.environ.get("TF_N_TASKS", "5"))    # how many tasks to pick from the proposals
WORK = ROOT / "work"          # clone of click and scratch worktrees (not committed)
# TF_OUT: separate output dir, e.g. for a parallel run. Holds generated Harbor tasks, logs and reports (committed as sample output).
OUT = Path(os.environ.get("TF_OUT", ROOT / "out"))
CACHE = ROOT / "cache"        # recorded model responses, so a run can be replayed without a key
TASKS = OUT / "tasks"
LOGS = OUT / "logs"
REPORTS = OUT / "reports"

# Proposed pass marks for the per-task report card.
MIN_MUTATION_KILL = 0.7
MIN_PAIR_DISTANCE = 0.5
FLAKY_RUNS = 3
MAX_REPAIRS = int(os.environ.get("TF_MAX_REPAIRS", "2"))   # repair rounds after the first try (2 = 3 attempts, 3 = 4)

# Model settings. Keys are read from the environment only.
PROVIDER = os.environ.get("TF_PROVIDER", "anthropic")   # anthropic | openai (any OpenAI-compatible API)
MODEL = os.environ.get("TF_MODEL", "")
BASE_URL = os.environ.get("TF_BASE_URL", "")            # optional, for OpenAI-compatible servers
