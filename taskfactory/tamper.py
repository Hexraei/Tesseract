"""Tamper runs: three wrong solutions go through Harbor's oracle path; each must score 0.0.
  empty      does nothing
  broken     applies the real patch, then breaks the package so every test fails (a regression gives 0.0)
  edit-tests applies no fix and rewrites the feature tests (in /app/tests and /tests) to pass trivially
If any variant scores above 0.0, the verifier can be fooled and the task is not trustworthy."""
import shutil
import tempfile
from pathlib import Path

from . import validate

HEAD = "#!/bin/bash\ncd /app\n"
VARIANTS = {
    "empty": HEAD + "true\n",
    "broken": HEAD + "git apply /solution/solution.patch\necho 'raise RuntimeError(\"tampered\")' >> src/click/__init__.py\n",
    "edit-tests": HEAD + "for f in tests/test_feature_*.py /tests/test_feature_*.py; do\n"
                         "  [ -f \"$f\" ] && printf 'def test_always_passes():\\n    assert True\\n' > \"$f\"\n"
                         "done\ntrue\n",
}


def tamper(task_dir):
    task_dir = Path(task_dir)
    out = {}
    for name, script in VARIANTS.items():
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / task_dir.name
            shutil.copytree(task_dir, copy)
            (copy / "solution" / "solve.sh").write_text(script)
            r = validate.harbor(copy, "oracle", f"tamper-{name}")
        out[name] = {"reward": r["reward"], "held": r["reward"] == 0.0}
    return {"task": task_dir.name, "variants": out, "all_held": all(v["held"] for v in out.values())}
