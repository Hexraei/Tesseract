"""Docker-free pre-check on the host: new tests fail before, pass after, old tests keep passing.
This is a fast filter. The official validation is still harbor nop/oracle in Docker (validate.py)."""
import os
import re
import shutil
import sys
from pathlib import Path

from . import config
from .util import NO_WINDOW, run, write

PY = os.environ.get("TF_PYTHON", sys.executable)
GIT = ["git", "-c", "user.name=tf", "-c", "user.email=tf@example.invalid"]
LINE = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S.*?)(?: - .*)?$")


def parse_ra(out):
    res = {}
    for line in out.splitlines():
        m = LINE.match(line)
        if m:
            res[m.group(2).strip()] = m.group(1)
    return res


def _force_remove(func, path, _exc):
    # Windows: git object files are read-only, so a plain rmtree leaves the old tree behind.
    os.chmod(path, 0o700)
    func(path)


def fresh_tree(clone, name):
    wt = config.WORK / "wt" / name
    if wt.exists():
        shutil.rmtree(wt, onexc=_force_remove)
    wt.mkdir(parents=True)
    import subprocess
    subprocess.run(["tar", "-x", "-C", str(wt)], input=run_bytes(clone), check=True, creationflags=NO_WINDOW)
    run(GIT + ["init", "-q"], cwd=wt, check=True)
    run(GIT + ["add", "-A"], cwd=wt, check=True)
    run(GIT + ["commit", "-qm", "base"], cwd=wt, check=True)
    return wt


def run_bytes(clone):
    import subprocess
    return subprocess.run(["git", "archive", config.BASE_TAG], cwd=clone, capture_output=True, check=True,
                          creationflags=NO_WINDOW).stdout


def pytest(wt, args, timeout=600):
    env = dict(os.environ, PYTHONPATH=str(Path(wt) / "src"), PYTHONDONTWRITEBYTECODE="1")
    p = run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-rA", "-q", "--continue-on-collection-errors", *args],
            cwd=wt, env=env, timeout=timeout)
    return p, parse_ra(p.stdout)


def baseline(clone):
    """Existing tests that pass at the base commit (pass_to_pass)."""
    f = config.OUT / "baseline_pass.json"
    if f.exists():
        import json
        return json.loads(f.read_text())
    wt = fresh_tree(clone, "baseline")
    p, res = pytest(wt, ["tests"])
    passed = sorted(k for k, v in res.items() if v == "PASSED")
    if p.returncode not in (0,) or not passed:
        raise RuntimeError(f"{config.NAME}'s own tests do not pass at the base commit here:\n" + p.stdout[-2000:])
    # run twice, keep only stable tests
    p2, res2 = pytest(wt, ["tests"])
    passed = sorted(set(passed) & {k for k, v in res2.items() if v == "PASSED"})
    passed = [k for k in passed if "0x" not in k]  # test ids containing memory addresses change on every run
    import json
    write(f, json.dumps(passed))
    return passed


def prune_tests(test_src, test_ids):
    """Remove the test functions (module level or in a class) named in test_ids. None if nothing was removed."""
    import ast
    names = {k.split("::")[-1].split("[")[0] for k in test_ids}
    lines = test_src.split("\n")
    drop = []
    for node in ast.walk(ast.parse(test_src)):
        body = getattr(node, "body", [])
        for d in body if isinstance(body, list) else []:   # a Lambda or conditional expression has an expression as its body
            if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef)) and d.name in names:
                start = min([d.lineno] + [x.lineno for x in d.decorator_list])
                drop.append((start - 1, d.end_lineno))
    if not drop:
        return None
    for a, b in sorted(drop, reverse=True):
        del lines[a:b]
    return "\n".join(lines)


def check(clone, task_id, gen, p2p):
    """Returns (ok, info). info has the patch and fail_to_pass on success, or an error text for the repair loop."""
    from .edits import apply_edits
    wt = fresh_tree(clone, task_id)
    test_rel = f"tests/test_feature_{task_id}.py"
    write(wt / test_rel, gen["test_file"])
    p, before = pytest(wt, [test_rel])
    try:
        apply_edits(wt, gen["edits"])
    except ValueError as e:
        return False, {"error": f"edit problem: {e}"}
    if os.environ.get("TF_REPAIR_V2"):     # a broken source file otherwise shows up only as "collected 0 tests"
        for f in {e[0] for e in gen["edits"]}:
            src = (wt / f).read_text() if f.endswith(".py") and (wt / f).exists() else None
            try:
                src is None or compile(src, f, "exec")
            except SyntaxError as e:
                around = "\n".join(f"{n:>5}: {t}" for n, t in enumerate(src.split("\n"), 1) if abs(n - (e.lineno or 0)) <= 6)
                return False, {"error": f"edit problem: after your edits {f} is not valid Python ({e.msg}, line {e.lineno}). "
                                        f"The file around that line now reads:\n{around}"}
    patch = run(GIT + ["diff", "--", "src"], cwd=wt).stdout
    if not patch.strip():
        return False, {"error": "empty patch"}
    p, after = pytest(wt, [test_rel])
    feats = sorted(k for k in after if k.startswith(test_rel))
    if len(feats) < 3:
        out = p.stdout[-1500:] + ("\n" + p.stderr[-1500:] if os.environ.get("TF_REPAIR_V2") else "")
        return False, {"error": f"need at least 3 feature tests, collected {len(feats)} after the change.\n{out}"}
    bad = [k for k in feats if after[k] != "PASSED"]
    if bad:
        detail = p.stdout[-2500:]
        if os.environ.get("TF_REPAIR_V2"):   # short tracebacks of only the failing tests, instead of the -rA summary tail
            detail = pytest(wt, ["--tb=short", "-p", "no:warnings", *bad[:6]])[0].stdout[-3500:]
        return False, {"error": "feature tests fail after the change: " + ", ".join(bad) + "\n" + detail}
    early = [k for k in feats if before.get(k) == "PASSED"]
    if early and os.environ.get("TF_PRUNE_EARLY") and not gen.get("pruned"):
        pruned = prune_tests(gen["test_file"], early)
        if pruned and len({k.split("::")[-1].split("[")[0] for k in feats} - {k.split("::")[-1].split("[")[0] for k in early}) >= 3:
            # Tests that already pass on the old code do not test the feature: the factory drops them and checks again.
            ok, info = check(clone, task_id, dict(gen, test_file=pruned, pruned=sorted(early)), p2p)
            if ok:
                gen["test_file"], gen["pruned"] = pruned, sorted(early)
            return ok, info
    if early:
        return False, {"error": "these feature tests already PASS before the change (all must fail): " + ", ".join(early)
                       + "\nSo they do not exercise the new behaviour. "
                         "Rewrite them to call the NEW name or option you add, and to assert a "
                         "result that cannot happen on the unmodified code (an AttributeError, TypeError or a different value there)."}
    p, full = pytest(wt, ["tests"])
    regress = [k for k in p2p if full.get(k) != "PASSED"]
    if regress:
        return False, {"error": "existing tests broke: " + ", ".join(regress[:10])}
    return True, {"patch": patch, "fail_to_pass": feats, "workdir": str(wt)}
