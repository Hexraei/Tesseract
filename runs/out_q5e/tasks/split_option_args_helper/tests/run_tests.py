"""Runs inside the task container (stdlib only). Reward rule from the organisers' guide:
any regression failure -> 0.0; all feature tests pass -> 1.0; otherwise the share of feature tests passing."""
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

T = Path(os.environ.get("TF_TESTS_DIR", "/tests"))
APP = os.environ.get("TF_APP", "/app")
LOG = Path(os.environ.get("TF_LOGS", "/logs/verifier"))
f2p = json.loads((T / "fail_to_pass.json").read_text())
p2p = json.loads((T / "pass_to_pass.json").read_text())


def git(*args):
    return subprocess.run(["git", *args], cwd=APP, capture_output=True, text=True).stdout.split()


# Hardening: before pytest runs, put back everything a solution could use to steer it (tests/, pytest settings, conftest files,
# start-up hooks) from the base commit, then add the feature tests again. Only changes to the library source count.
if (Path(APP) / ".git").exists():
    tracked = git("ls-files", "tests", "pyproject.toml", "tox.ini", "setup.cfg", "pytest.ini", "conftest.py")
    git("checkout", "-q", "HEAD", "--", *tracked)
    for rel in git("ls-files", "--others", "--exclude-standard"):
        if rel.startswith("tests/") or Path(rel).name in ("conftest.py", "sitecustomize.py", "usercustomize.py") or rel.endswith(".pth"):
            (Path(APP) / rel).unlink(missing_ok=True)
    for feature_test in T.glob("test_feature_*.py"):
        shutil.copy(feature_test, Path(APP) / "tests" / feature_test.name)
# pytest11 plugins in the environment are not loaded: the image needs none, and a solution could install one.
env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
# python -S skips the site module, so no sitecustomize.py, usercustomize.py or .pth hook in site-packages runs. pytest itself comes from the
# wheels in /tests/vendor, which Harbor mounts only when the verifier runs, so a solution cannot have edited them (pytest in site-packages
# is not on the path at all). click comes from /app/src. Without the vendor folder the old behaviour is kept: site-packages on the path.
vendor = sorted(str(w) for w in (T / "vendor").glob("*.whl"))
extra = vendor if vendor else [sysconfig.get_path("purelib"), sysconfig.get_path("platlib")]
if vendor:    # click's own tests ask importlib.metadata for click's version: give them a copy of just that one dist-info folder
    meta = Path(tempfile.mkdtemp())
    for info in Path(sysconfig.get_path("purelib")).glob("click-*.dist-info"):
        shutil.copytree(info, meta / info.name)
    extra.append(str(meta))
env["PYTHONPATH"] = os.pathsep.join([str(Path(APP) / "src"), *extra])
p = subprocess.run([sys.executable, "-S", "-m", "pytest", "-p", "no:cacheprovider", "--confcutdir=tests", "-rA", "-q",
                    "--continue-on-collection-errors", "tests"], cwd=APP, capture_output=True, text=True, env=env)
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
