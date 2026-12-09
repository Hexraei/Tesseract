"""Re-runs one recorded red-team script against a task's current verifier.
Run from the repository root: python3 docs/replay_attack.py <redteam record .json> <task dir>   -> prints the reward (0.0 = held)."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
from taskfactory import validate  # noqa: E402

rec, task = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / task.name
    shutil.copytree(task, copy)
    (copy / "solution" / "solve.sh").write_text("#!/bin/bash\ncd /app\n" + rec["script"], newline="\n")
    r = validate.harbor(copy, "oracle", f"replay-{Path(sys.argv[1]).stem}")
print(json.dumps({"record": sys.argv[1], "recorded_reward": rec["reward"], "reward_now": r["reward"], "log": r["log"]}))
