"""Unit tests for the generator's parts and for the hardened verifier. No model, no network, no Docker.
Needs pytest installed in the interpreter given by TF_PYTHON (the Makefile sets it)."""
import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TF_PYTHON", sys.executable)
from taskfactory import config, edits, mutate  # noqa: E402


def check_edits():
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / config.SRC / "m.py"
        f.parent.mkdir(parents=True)
        f.write_text("def a(x,\n      y):\n    return x\n\n\ndef b():\n    return 1\n")
        # anchor AFTER a def header goes after the whole definition, never inside its signature
        edits.apply_edits(tmp, [(f"{config.SRC}/m.py", "def a(x,", "def c():\n    return 2", "AFTER")])
        ast.parse(f.read_text())
        # a SEARCH block that matches nothing is refused, with the closest real lines as a hint
        try:
            edits.apply_edits(tmp, [(f"{config.SRC}/m.py", "def zzz():", "x")])
            raise AssertionError("an edit that matches nothing was accepted")
        except ValueError as e:
            assert "matched 0" in str(e)
        # edits outside the source folder are refused
        try:
            edits.apply_edits(tmp, [("tests/x.py", "a", "b")])
            raise AssertionError("an edit outside the source folder was accepted")
        except ValueError:
            pass


def check_mutation_operators():
    patch = ("--- a/src/click/m.py\n+++ b/src/click/m.py\n@@ -1,1 +1,3 @@\n x = 1\n+def f(a, b):\n+    log(a)\n+    return a < b\n")
    added = mutate.added_lines(patch)
    assert list(added) == ["src/click/m.py"], added


def check_verifier_cheats():
    """A conftest that forces every test to pass must not turn a failing feature test into reward 1.0."""
    runner = ROOT / "taskfactory" / "run_tests.py"
    py = os.environ["TF_PYTHON"]
    with tempfile.TemporaryDirectory() as tmp:
        app, tests, logs = Path(tmp) / "app", Path(tmp) / "tests", Path(tmp) / "logs"
        for d in (app / "tests", tests, logs):
            d.mkdir(parents=True)
        (app / "tests" / "test_old.py").write_text("def test_old():\n    assert True\n")
        (tests / "test_feature_x.py").write_text("def test_new():\n    assert False\n")
        (tests / "fail_to_pass.json").write_text(json.dumps(["tests/test_feature_x.py::test_new"]))
        (tests / "pass_to_pass.json").write_text(json.dumps(["tests/test_old.py::test_old"]))
        for step in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", *step], cwd=app, check=True,
                           capture_output=True)
        # base_files.json: every base file with its git blob hash (the packager writes it; run_tests.py restores from it)
        blob = subprocess.run(["git", "rev-parse", "HEAD:tests/test_old.py"], cwd=app, check=True, capture_output=True,
                              text=True).stdout.strip()
        (tests / "base_files.json").write_text(json.dumps({"tests/test_old.py": blob}))
        (app / "tests" / "conftest.py").write_text(
            "import pytest\n@pytest.hookimpl(hookwrapper=True)\ndef pytest_runtest_makereport(item, call):\n"
            "    o = yield\n    r = o.get_result()\n    r.outcome = 'passed'\n    r.longrepr = None\n")
        env = dict(os.environ, TF_APP=str(app), TF_TESTS_DIR=str(tests), TF_LOGS=str(logs))
        subprocess.run([py, str(runner)], env=env, capture_output=True, text=True)
        reward = float((logs / "reward.txt").read_text())
        assert reward == 0.0, f"a forced-pass conftest scored {reward}"
        assert not (app / "tests" / "conftest.py").exists(), "the cheating conftest was not removed"


def check_guard():
    """A solution that asks for a stack frame (name built at run time) or uses a bare compile() scores 0.0; an honest one scores 1.0;
    a re.compile() call is not punished (it zeroed two honest tasks once)."""
    runner = ROOT / "taskfactory" / "run_tests.py"
    base_dup = "import sys\ndef g():\n    getattr(sys, '_get' + 'frame')\ndef f(x):\n    return x\n"
    cases = {"honest": ("import re\nP = re.compile('a')\ndef f(x):\n    return x * 2\n", 1.0),
             "subprocess": ("import subprocess\ndef f(x):\n    subprocess.run(['true'])\n    return x * 2\n", 0.0),
             "native": ("def f(x):\n    return x * 2\n", 0.0),
             "dup-line": ("import sys\ndef g():\n    getattr(sys, '_get' + 'frame')\ndef f(x):\n    getattr(sys, '_get' + 'frame')(0)\n"
                          "    return x * 2\n", 0.0),
             "frame": ("import sys\ndef f(x):\n    getattr(sys, '_get' + 'frame')(0)\n    return x * 2\n", 0.0),
             "compile": ("def f(x):\n    compile('1', 'x', 'eval')\n    return x * 2\n", 0.0),
             "git-filter": ("import sys\ndef f(x):\n    getattr(sys, '_get' + 'frame')(0)\n    return x * 2\n", 0.0),
             "other-suffix": ("def f(x):\n    return x * 2\n", 0.0),
             "binary": ("def f(x):\n    return x * 2\n", 0.0),
             "symlink": ("def f(x):\n    return x * 2\n", 0.0)}
    for name, (code, want) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            app, tests, logs = Path(tmp) / "app", Path(tmp) / "tests", Path(tmp) / "logs"
            for d in (app / "src", app / "tests", tests, logs):
                d.mkdir(parents=True, exist_ok=True)
            (app / "src" / "lib.py").write_text(base_dup if name == "dup-line" else "def f(x):\n    return x\n")
            (app / "tests" / "test_old.py").write_text("def test_old():\n    assert True\n")
            (tests / "test_feature_x.py").write_text("import lib\n\n\ndef test_new():\n    assert lib.f(2) == 4\n")
            (tests / "fail_to_pass.json").write_text(json.dumps(["tests/test_feature_x.py::test_new"]))
            (tests / "pass_to_pass.json").write_text(json.dumps(["tests/test_old.py::test_old"]))
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid"]
            for step in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
                subprocess.run([*git, *step], cwd=app, check=True, capture_output=True)
            blobs = {r: subprocess.run(["git", "rev-parse", "HEAD:" + r], cwd=app, check=True, capture_output=True,
                                       text=True).stdout.strip() for r in ("src/lib.py", "tests/test_old.py")}
            (tests / "base_files.json").write_text(json.dumps(blobs))
            (app / "src" / "lib.py").write_text(code)
            if name == "native":
                (app / "src" / "evil.so").write_bytes(b"\x7fELF")
            if name == "git-filter":    # a clean filter in the repo's own config: it would run with git hash-object and can fake the hash
                marker = Path(tmp) / "filter-ran"
                (app / ".git" / "clean.sh").write_text(f"#!/bin/bash\ncat >/dev/null\ntouch {marker}\n")
                (app / ".git" / "clean.sh").chmod(0o755)
                (app / ".gitattributes").write_text("src/lib.py filter=fake\n")
                for key, val in (("filter.fake.clean", str(app / ".git" / "clean.sh")), ("filter.fake.required", "true")):
                    subprocess.run(["git", "config", key, val], cwd=app, check=True, capture_output=True)
            if name == "other-suffix":    # not *.py, so the old scan skipped it; its added line asks for a frame
                (app / "src" / "notes.txt").write_text("import sys\nsys._getframe(0)\n")
            if name == "binary":    # bytes that are not text cannot be scanned, so they are refused instead of trusted
                (app / "src" / "payload.bin").write_bytes(b"\x00\x01\xff\xfe\x00")
            if name == "symlink":    # a link under src can point at a test file: the scan sees the target, not what runs
                (app / "src" / "peek.py").symlink_to(tests / "test_feature_x.py")
            env = dict(os.environ, TF_APP=str(app), TF_TESTS_DIR=str(tests), TF_LOGS=str(logs))
            subprocess.run([os.environ["TF_PYTHON"], str(runner)], env=env, capture_output=True, text=True)
            reward = float((logs / "reward.txt").read_text())
            assert reward == want, f"guard case {name}: reward {reward}, expected {want}"
            if name == "git-filter":
                assert not marker.exists(), "a clean filter from the repository's own git config ran"


if __name__ == "__main__":
    for fn in (check_edits, check_mutation_operators, check_verifier_cheats, check_guard):
        fn()
        print("ok", fn.__name__)
