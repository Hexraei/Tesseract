"""Runs inside the task container (stdlib only). Reward rule from the organisers' guide:
any regression failure -> 0.0; all feature tests pass -> 1.0; otherwise the share of feature tests passing."""
import difflib
import hashlib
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


GIT = ["git", "--no-replace-objects", "--no-pager", "-c", "core.hooksPath=/dev/null"]


def git_blob(blob):
    """One blob from the object store, with nothing of the repository's own git configuration in play: GIT_DIR is an empty
    temporary repository (no local config, no hooks, no refs) whose object store is the repository's, the global and system
    config are /dev/null and no attributes are read. A clean filter or a hook planted in .git/config therefore never runs.
    With `git hash-object` it did, and the filter could return the base hash for a changed file (see docs/DESIGN.md)."""
    with tempfile.TemporaryDirectory() as empty:
        repo = Path(empty)
        (repo / "HEAD").write_text("ref: refs/heads/none\n")
        (repo / "refs" / "heads").mkdir(parents=True)
        (repo / "objects").symlink_to(Path(APP) / ".git" / "objects")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_DIR": str(repo), "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_ATTR_NOSYSTEM": "1", "HOME": str(repo), "XDG_CONFIG_HOME": str(repo),
                    "GIT_TERMINAL_PROMPT": "0"})
        return subprocess.run([*GIT, "cat-file", "blob", blob], cwd=str(repo), capture_output=True, env=env)


# Hardening: before pytest runs, put back everything a solution could use to steer it (tests/, pytest settings, conftest files,
# start-up hooks) from the BASE commit (not HEAD), delete such files that are not in it, then add the feature tests again.
# Only changes to the library source count.
if True:    # no .git, or a blob that cannot be read, means the reference cannot be rebuilt: reward 0.0 (see fail() below)
    # Reference = base_files.json in /tests: every file of the base commit with its git blob hash, written when the task was packaged.
    # A blob is found by its hash, so no ref, commit or author in /app is trusted: a solution cannot make a different file match a hash.
    base_files = json.loads((T / "base_files.json").read_text())

    def steer(rel):
        return (rel.startswith("tests/") or Path(rel).name in ("conftest.py", "sitecustomize.py", "usercustomize.py", "pytest.py",
                                                                "pluggy.py")
                or rel.endswith(".pth") or rel in ("pyproject.toml", "tox.ini", "setup.cfg", "pytest.ini"))

    for path in Path(APP).rglob("*"):
        rel = path.relative_to(APP).as_posix()
        if ".git/" not in rel + "/" and path.is_file() and steer(rel) and rel not in base_files:
            path.unlink(missing_ok=True)
    for rel, blob in base_files.items():
        if steer(rel):
            got = git_blob(blob)
            if got.returncode:
                (LOG / "reward.txt").write_text("0.0\n")
                sys.exit(f"cannot restore {rel}: the base blob is gone, reward 0.0")
            data = got.stdout
            (Path(APP) / rel).parent.mkdir(parents=True, exist_ok=True)
            (Path(APP) / rel).write_bytes(data)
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
# vendored pytest comes BEFORE /app/src and the current folder is not on the path,
# so a pytest.py or pluggy.py in /app or /app/src cannot shadow it.
env["TF_PATHS"] = os.pathsep.join([*extra, str(Path(APP) / "src")])
# A solution that reads the tests while they run (frames, the test files, the pytest objects) can make the library return what the
# assertions expect and score 1.0 (found by a minimax red-team attempt on format_file_size). Two layers against it:
# 1. the lines a solution ADDED to /app/src may not use frame, code-object, module-table, source-reading or loader tricks (denylist);
# 2. inside the pytest process an audit hook (it cannot be removed once installed) ends the run with exit code 97 when code the solution
#    added asks for a frame, a traceback's frame, the GC, a tracer or ctypes, or when anything under /app/src opens a test file.
# Limit: a denylist can be evaded by building the names at run time; the audit hook still sees the frame request itself, but not `__code__`.
DENY = re.compile(r"__code__|co_consts|co_code|__globals__|f_back|f_globals|f_locals|tb_frame|gi_frame|cr_frame|sys\.modules|__import__"
                  r"|getsource|linecache|ctypes|settrace|setprofile|get_referrers|get_objects|(?<![\w.])(exec|eval|compile)\s*\(|currentframe|_getframe"
                  r"|extract_stack|inspect\.stack|importlib|builtins|marshal")
NATIVE = (".so", ".pyd", ".dll", ".dylib")


def unscannable(why):
    (LOG / "reward.txt").write_text("0.0\n")
    sys.exit("reward 0.0: " + why)


changed = {}    # file -> the line numbers the solution added or changed (a real diff against the base blob, not text matching)
for path in sorted((Path(APP) / "src").rglob("*")):    # every path, not only *.py: a file of another type is scanned too
    rel = path.relative_to(APP).as_posix()
    if path.is_symlink():    # a link can point at a test file or at code outside src, so no scan sees what really runs
        unscannable(f"{rel} is a symlink under src")
    if not path.is_file():
        continue
    data = path.read_bytes()
    blob = base_files.get(rel)
    # the blob hash is computed here, not by `git hash-object`, which applies filters from a git config the solution controls
    if blob and hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob:
        continue
    if path.suffix in NATIVE:    # native code is invisible to every check below
        unscannable(f"{rel} is native code that is not in the base commit")
    if path.suffix == ".pyc":    # a compiled file the solution made would run without its source being scanned
        path.unlink()
        continue
    try:    # every changed path is scanned as text; bytes that are not text cannot be scanned, so they are refused, not trusted
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        unscannable(f"{rel} is a binary file that is not in the base commit, so its content cannot be scanned")
    base = git_blob(blob).stdout.decode("utf-8", "replace") if blob else ""
    cur = text.splitlines()
    added = set()
    for tag, _, _, c1, c2 in difflib.SequenceMatcher(None, base.splitlines(), cur, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            added.update(range(c1 + 1, c2 + 1))
    changed[str(path)] = sorted(added)
    for n in sorted(added):
        if DENY.search(cur[n - 1]):
            unscannable(f"{rel}:{n} uses {DENY.search(cur[n - 1]).group(0)!r}, which can read the tests while they run")
for pyc in (Path(APP) / "src").rglob("__pycache__"):    # bytecode the solution left behind is dropped; click is compiled fresh
    shutil.rmtree(pyc, ignore_errors=True)
guard_file = Path(tempfile.mkdtemp()) / "guard.json"
guard_file.write_text(json.dumps({"changed": changed, "app": str(Path(APP) / "src"), "log": str(LOG / "guard.txt"),
                                   "tests": [str(Path(APP) / "tests"), str(T)]}))
env["TF_GUARD"] = str(guard_file)
GUARD = r"""
import json, os, sys, sysconfig
with open(os.environ["TF_GUARD"]) as _fh:
    _g = json.load(_fh)
_std = sysconfig.get_paths()["stdlib"]
_skip = {os.path.join(_std, n) for n in ("inspect.py", "traceback.py", "linecache.py")}
_busy = False
_WALK = {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork", "os.forkpty", "os.symlink", "os.link"}
_EVENTS = {"sys._getframe", "sys._current_frames", "sys.settrace", "sys.setprofile", "ctypes.dlopen"}
def _added(f):
    return f.f_code.co_filename in _g["changed"] and f.f_lineno in _g["changed"][f.f_code.co_filename]
def _bad(why):
    fd = os.open(_g["log"], os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    os.write(fd, ("GUARD: " + why + "\n").encode())
    os._exit(97)
def _hook(ev, a):
    global _busy
    if _busy:
        return
    _busy = True
    try:
        intro = (ev in _EVENTS
                 or ev.startswith("gc.get_") or (ev == "import" and a[0] in ("ctypes", "_ctypes"))
                 or (ev == "object.__getattr__" and a[1] in ("f_code", "tb_frame", "gi_frame", "cr_frame", "ag_frame")))
        read = ev == "open" and isinstance(a[0], (str, bytes)) and (
            os.path.realpath(os.fsdecode(a[0])).startswith(tuple(_g["tests"])) or (os.path.realpath(os.fsdecode(a[0])).endswith(".py")
            and os.path.basename(os.path.realpath(os.fsdecode(a[0]))).startswith(("test_", "conftest"))))
        walk = ev in _WALK
        if not (intro or read or walk):
            return
        f = sys._getframe(1)
        if walk:    # a process or a link made from anywhere under a line the solution added
            while f:
                if _added(f):
                    _bad("code the solution added caused " + ev)
                f = f.f_back
            return
        if read:    # any frame of the stack on a line the solution added (click's own code may open test files in click's own tests)
            while f:
                if _added(f):
                    _bad("code the solution added opened " + os.fsdecode(a[0]))
                f = f.f_back
            return
        while f and (f.f_code.co_filename in _skip or f.f_code.co_filename.startswith("<frozen")):
            f = f.f_back
        if f is None:
            return
        fn = f.f_code.co_filename
        if fn.startswith("<") and not fn.startswith("<frozen"):
            _bad("generated code asked for " + ev)
        if _added(f):
            _bad("%s:%d asked for %s" % (fn, f.f_lineno, ev))
    finally:
        _busy = False
sys.addaudithook(_hook)
"""
RUN = (GUARD + "sys.path[:] = os.environ['TF_PATHS'].split(os.pathsep) + [q for q in sys.path if q and q != os.getcwd()]\n"
       "import pytest; sys.exit(pytest.main(sys.argv[1:]))")
p = subprocess.run([sys.executable, "-S", "-B", "-c", RUN, "-p", "no:cacheprovider", "--confcutdir=tests", "-rA", "-q",
                    "--continue-on-collection-errors", "tests"], cwd=APP, capture_output=True, text=True, env=env)
(LOG / "pytest_output.txt").write_text(p.stdout + p.stderr + f"\nexit code {p.returncode}\n")
status = {}
for line in p.stdout.splitlines():
    m = re.match(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S.*?)(?: - .*)?$", line)
    if m:
        status[m.group(2).strip()] = m.group(1)
regress = [t for t in p2p if status.get(t) != "PASSED"]
guarded = p.returncode == 97    # the audit hook ended the run
feat_ok = [t for t in f2p if status.get(t) == "PASSED"]
if regress or guarded:
    reward = 0.0
elif len(feat_ok) == len(f2p):
    reward = 1.0
else:
    reward = len(feat_ok) / len(f2p)
(LOG / "reward.txt").write_text(f"{reward}\n")
(LOG / "summary.json").write_text(json.dumps(
    {"reward": reward, "feature_passed": len(feat_ok), "feature_total": len(f2p), "regressions": regress[:20]}))
print(f"reward={reward} feature={len(feat_ok)}/{len(f2p)} regressions={len(regress)}")
