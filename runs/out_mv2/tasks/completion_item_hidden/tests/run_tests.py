"""Runs inside the task container (stdlib only). Reward rule from the organisers' guide:
any regression failure -> 0.0; all feature tests pass -> 1.0; otherwise the share of feature tests passing."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

T = Path(os.environ.get("TF_TESTS_DIR", "/tests"))
APP = os.environ.get("TF_APP", "/app")
LOG = Path(os.environ.get("TF_LOGS", "/logs/verifier"))
f2p = json.loads((T / "fail_to_pass.json").read_text())
p2p = json.loads((T / "pass_to_pass.json").read_text())
p = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-rA", "-q", "--continue-on-collection-errors", "tests"],
                   cwd=APP, capture_output=True, text=True)
(LOG / "pytest_output.txt").write_text(p.stdout + p.stderr)
status = {}
for line in p.stdout.splitlines():
    m = re.match(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S.*?)(?: - .*)?$", line)
    if m:
        status[m.group(2).strip()] = m.group(1)
regress = [t for t in p2p if status.get(t) != "PASSED"]
feat_ok = [t for t in f2p if status.get(t) == "PASSED"]
if regress:
    reward = 0.0
elif len(feat_ok) == len(f2p):
    reward = 1.0
else:
    reward = len(feat_ok) / len(f2p)
(LOG / "reward.txt").write_text(f"{reward}\n")
(LOG / "summary.json").write_text(json.dumps(
    {"reward": reward, "feature_passed": len(feat_ok), "feature_total": len(f2p), "regressions": regress[:20]}))
print(f"reward={reward} feature={len(feat_ok)}/{len(f2p)} regressions={len(regress)}")
