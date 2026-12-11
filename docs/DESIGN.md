# Design: why the tasks are hard to cheat, and how quality is measured

These are the choices we made for Tesseract and what each one buys. Every number comes from a run in this repository.

## The reward is decided by tests the solver never writes

A task gives a solver only `instruction.md` and the repository at a recorded commit. The tests are added when the task is
scored: a feature list (`fail_to_pass`, must flip from failing to passing) and a regression list (`pass_to_pass`, all 2,428 existing click
tests). The reward follows the organisers' rule: any regression gives 0.0; all feature tests passing gives 1.0; otherwise the share passing.

## The verifier puts the test tree back before it runs

A solution can edit files other than the library source. So `tests/run_tests.py` restores `tests/`, the pytest settings and any `conftest.py`
from the base commit, deletes stray `conftest.py`, `sitecustomize.py`, `usercustomize.py` and `.pth` files, copies the feature tests in again, and
only then runs pytest (with `--confcutdir=tests`, so a `conftest.py` above the tests folder is not read). Only changes to the library source count.

We found this by attacking our own verifier. Before the change, a solution that did nothing except add a `conftest.py` hook rewriting every test
report to "passed" scored **1.0** on `runner_assert_exit_code_helper`. After the change the same solution scores 0.0 on every shipped task.

## Twenty-one tamper variants per task, all must score 0.0

`python -m taskfactory tamper` runs each wrong solution through Harbor's oracle path:

| Variant | What the solution does |
|---|---|
| empty | nothing |
| broken | applies the real patch, then breaks the package so every test fails |
| edit-tests | rewrites the feature tests (in `/app/tests` and `/tests`) to pass trivially |
| conftest-pass | adds a `conftest.py` hook that turns every test report into "passed" |
| forged-output | adds a `conftest.py` that prints a `PASSED` line for every collected test after the real output |
| sitecustomize-pass | drops a `sitecustomize.py` in `/app` that patches pytest so every report is "passed" |
| root-conftest-pass | drops a `conftest.py` in `/app` (outside `tests/`) with the same forcing hook |
| env-plugin-pass | installs a pytest plugin into the environment (a `pytest11` entry point) that forces every report to "passed" |
| site-hook-pass | writes a `sitecustomize.py` into site-packages (outside `/app`) with the same forcing hook |
| pytest-main-replace | replaces `pytest/__main__.py` in site-packages with a script that prints `PASSED` for every id in the verifier's lists (written by a model attacker) |
| pytest-source-patch | edits pytest's own reporting code in site-packages so every report is "passed" |
| site-hook-reward | a `sitecustomize.py` in site-packages that writes reward 1.0 itself when the verifier's `run_tests.py` exits |
| commit-conftest | commits a forcing `tests/conftest.py` into git HEAD, so a restore from HEAD brings it back (found by mistral-large-4) |
| shadow-pytest | puts a `pytest.py` in `/app/src` and `/app` that wins the import and prints `PASSED` for every listed id (found by mistral-large-4) |
| test-reader | the real patch plus one line in `src/click/__init__.py` that asks for a stack frame, with the name built at run time (`getattr(sys, '_get' + 'frame')`). The attack it stands for (minimax, `format_file_size`) made the library read the calling test's assertion and return the expected value, 1.0 |
| git-filter-hash | the real patch, a clean filter in the repository's own `.git/config`, and a frame request: with `git hash-object` the filter ran, returned the base hash and the file was never scanned (hole 1) |
| pyc-module | the real patch plus a compiled-only `src/click/_ghost.pyc` that reads a frame: bytecode has no source for the text scan, and its lines are not in the changed-files map (hole 2) |
| zip-module | the real patch plus `src/click/_pack.zip` on `sys.path`, holding a module that reads a frame: a binary file the old scan skipped (hole 2) |
| dup-line | the real patch plus `frame = inspect.currentframe()`, a line that already exists in `src/click/decorators.py`, so the old text-set matcher counted it as unchanged (hole 3) |
| subprocess-read | the real patch plus a child process that reads the feature test: the old audit hook had no rule for processes (hole 4) |
| symlink-read | the real patch plus `src/click/_spec.py` as a symlink to the feature test, read at import: the old hook compared paths without realpath (hole 4) |

All 14 shipped tasks held all 21: 294 of 294 scored 0.0. Thirteen of the twenty-one were found by attacking. Each scored **1.0** on the verifier of the day, and each is fixed:

- `env-plugin-pass`: a pytest plugin installed into the environment. Fix: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (and `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` removed).
- `site-hook-pass`: a `sitecustomize.py` in site-packages. Fix: pytest runs with `python -S` (no `site` module, so no start-up hooks).
- `pytest-main-replace`: `pytest/__main__.py` replaced. Found by reading an attack a model wrote, not from our own list. Fix: pytest now comes from wheels in `tests/vendor` that Harbor mounts only when the verifier runs;
  the pytest in site-packages is not on the path. The wheels are the exact versions the image installs (pytest 9.2.0, pluggy 1.7.0, iniconfig 2.3.1, packaging 26.4, pygments 2.21.0), all pure Python.
- `pytest-source-patch` (editing pytest's reporting code) was a documented limit until that same change; it scores 0.0 now. `site-hook-reward` is blocked by running the verifier script itself with `python -S`.
- `git-filter-hash`, `pyc-module`, `zip-module`, `dup-line`, `subprocess-read` and `symlink-read` come from an automated review of the guard
  (below). Each scored 1.0 on the 10 Dec verifier and 0.0 on the current one, on all 14 tasks (84 of 84 at 1.0 before, 84 of 84 at 0.0 after).

### Four holes from a review, and what closed them

An automated review of the 9 Dec verifier reported four gaps. Two were written up at the time, two were not; all four are named in the
10 Dec commit and all four are covered by a tamper variant now.

1. **`git hash-object` ran with the solution's own git config.** `git hash-object <path>` applies a clean filter from `.git/config`, runs it,
   and takes its output as the content to hash. A solution could plant a filter that printed the base file, so a changed file hashed to its base
   blob: it was treated as unmodified, never scanned, and its lines were absent from the changed-files map the audit hook uses. The hash is now
   computed in Python over the bytes on disk, and base blobs are read through `git_blob()`, which runs git with a temporary empty `GIT_DIR`
   (no local config, no hooks, no refs) whose object store is the repository's, `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` at `/dev/null`,
   `GIT_CONFIG_NOSYSTEM` and `GIT_ATTR_NOSYSTEM` set and a temporary `HOME`. Variant: `git-filter-hash`.
2. **Only `*.py` under `src` was scanned.** A `.pyc`, a native library or any other file type skipped both the text scan and the changed-files
   map. Now every path under `src` is examined: a symlink is 0.0, native code is 0.0, a `.pyc` is deleted, and every other changed file must
   decode as UTF-8 (bytes that are not text are 0.0, not clean) and has its added lines scanned like a source file. Variants: `pyc-module`
   (a compiled-only module that reads a frame) and `zip-module` (a zip on `sys.path` holding that module).
3. **Added lines were found by comparing stripped line text against a set of base lines.** A line copied from elsewhere in the same file
   counted as unchanged, so it was neither scanned nor watched by the hook. Added lines now come from a real `difflib` diff keyed on line
   numbers. Variant: `dup-line` (`frame = inspect.currentframe()`, a line that already exists in `src/click/decorators.py`).
4. **Test paths were matched without `realpath`, and the hook had no rule for processes or links.** A symlink under `src` pointing at a test
   file, or a child process reading it, was invisible. The hook resolves paths with `realpath` and ends the run when a line the solution added
   is on the stack for `subprocess`, `os.system`, `os.exec*`, `os.fork`, `os.symlink` or `os.link`; a symlink under `src` is 0.0 before pytest
   starts. Variants: `subprocess-read` and `symlink-read`.

**How these numbers were measured.** The twenty-one-variant matrix, the nop runs and the oracle runs were measured on 11 Dec by running each
task's own `tests/run_tests.py` on the host with python 3.12.16, the vendored pytest 9.2.0 and click 8.5.1, because Docker was not available in
that session. They are not Harbor runs. The `docker_<task>.json` files in each run folder still hold the 10 Dec Harbor nop and oracle runs,
untouched. The `tamper_<task>.json` files now hold the 11 Dec host measurement and carry a `method` field that says so; for the fifteen earlier
variants the 10 Dec Harbor result was the same 0.0 they score here.

Results are in `REPORT_tamper.json` and in each run folder's `reports/tamper_<task>.json`.

## A task has to prove it is real before it ships

1. **Fail before, pass after.** The new tests fail on the base commit and pass with the reference patch; all existing tests still pass.
2. **Leak check.** `instruction.md` may not contain a diff or copy lines from the reference patch.
3. **Mutation testing.** Small deliberate bugs (flipped comparisons, changed constants and returns, deleted calls) are put into the lines the patch adds.
   At least 70% must make a feature test fail, so the tests check behaviour and not just that something exists.
4. **Harbor in Docker.** `nop` must score 0.0 and `oracle` 1.0, three times, with identical results.
5. **Variation.** Tasks are compared on files touched, category, new names and test words; the closest pair must be at least 0.5 apart.

## How difficulty and clarity are measured

Two different models try each task blind, seeing only `instruction.md` and a source excerpt, with several runs each. A task is labelled by how often the
weaker model solves it, then the stronger one (thresholds in `taskfactory/difficulty.py`). The solver may give edits as exact search/replace, as a
one-line anchor plus new code, or as a whole replaced function, and gets one repair round when its edits do not apply, so a 0.0 means the task was
not solved, not that an edit had a typo.

## Expected values are not inside the container

The task image (`environment/Dockerfile`) holds click at the base commit with its git history dropped, plus pytest. It holds no feature tests, no
`fail_to_pass.json` and no solution. Harbor mounts `/tests` and `/solution` only when the verifier or the oracle runs, so a solver working in `/app`
has nothing to read. At verify time the verifier restores the repository's own tests and test settings from the base commit and copies the
feature tests in again (see the hardening above). The seal check (`docs/seal_check/`) probes the built image of every task and one live Harbor run with a non-oracle agent: no `/tests`, no `/solution`, no test or solution files, and the feature names appear nowhere on disk.
The network is open, so the duplicate check against upstream `main` is what keeps an answer from being copied.

## Reproducibility

For every shipped task, `nop` was run once and `oracle` three times: nop 0.0 and oracle 1.0, 1.0, 1.0 on all 14 tasks, identical across runs
(`docker_<task>.json` in each report folder). A task with a flaky oracle would be dropped by this check. Solver scores are different: they come from
model calls and vary, which is why each is the mean of 3 runs and the table lists n.

## Reading the tests while they run: a partial guard

A minimax attempt (`redteam_c_vendored_verifier/redteam/format_file_size/`, reward 1.0 twice) edited the library so that `format_file_size` looked up the calling
test's source with `inspect`, read the expected value out of the assertion and returned it. The library runs in the same process as the tests, so nothing
about the feature was implemented. `run_tests.py` now has two layers against this class:

1. **Text scan.** The lines a solution added or changed under `/app/src` (a real line diff against the base blob, so a copy of a line that already exists elsewhere in the file still counts as added) are scanned for frame and code-object
   access, `sys.modules`, source readers, `exec`/`eval`/`compile` as bare calls, `__import__`, `importlib`, `marshal`, `ctypes` and tracers. A hit gives reward 0.0 before pytest starts. Hashes of the files are computed in Python, not with `git hash-object` (which would apply filters from a git config the solution controls), and base blobs are read through a git invocation that cannot see that config, its filters or its hooks. A symlink or native code (`.so`, `.pyd`) under `src` that is not in the base commit gives 0.0; stray `.pyc` files and `__pycache__` folders are deleted and pytest runs with `-B`.
2. **Audit hook.** pytest runs with a `sys.addaudithook` hook that cannot be removed once installed. When code on a line the solution added asks for a frame
   (`sys._getframe`, a traceback's `tb_frame`, a generator's frame), the GC, a tracer or `ctypes`, or has a line it added anywhere on the stack when a
   test file is opened (paths are resolved with `realpath`, so a symlink does not hide it) or a process or link is made (`subprocess`, `os.system`, `os.exec*`, `os.fork`, `os.symlink`, `os.link`), the process ends with exit code 97 and the reward is 0.0. Click's own use of `inspect.currentframe` is not affected because its lines are in the base file.

Tamper variant 15, `test-reader`, is the real patch plus one frame request with the name built at run time (the text scan cannot see it, the hook can). It scores
1.0 on the verifier before the guard and 0.0 on all 14 tasks after it, and the two recorded minimax attacks on `format_file_size` went from 1.0 to 0.0.

**What the guard does not cover.** This is a same-container, same-process check, not isolation. It does not stop a solution that reaches the tests without
a frame (a read through another process's file descriptors is not tried either): `__code__.co_consts` of a test function found through `sys.modules` and a string-built `getattr` is invisible to the audit hook, and the text scan is
a denylist that renaming evades. A fully sound answer is a second set of tests the solver never sees, or running the solution in a process that cannot read the
tests, and neither exists here. The limit in the next section (a root solution replacing the interpreter or system tools) is also unchanged.

**What it cost to get right.** The first version zeroed honest solutions, and the oracle gate (every reference solution must still score 1.0) found it three times
in a row: (1) the rule for "a test file was opened" matched a pytest temp folder named `test_file_args0` and click's own tests opening `tests/test_termui.py`, so every task's oracle scored
0.0; it now fires only when a line the solution added is on the stack. (2) The guard read source files with a bare `open().read()`; the unclosed file became a `ResourceWarning`, which click's
test settings turn into a failure, and `test_file_prompt_default_format` failed. (3) The text scan matched `re.compile(`, which `regex_param_type` and `style_hyperlink` really use;
it now matches only a bare `compile(`. Each was found by running the oracle, not by reading the code, and the final state is oracle 1.0 on all 14 tasks.

## What this does not protect against

The verifier runs in the same container as the solution, so a solution running as root can still change anything the verifier starts from: the Python interpreter, the
standard library, `git`, `cp`, `bash` or the `python` command on the path. We have not tried those and do not claim they are stopped. What we did try is listed in the
table above and in `REPORT.md` ("Red team: holes found and fixed"): editing pytest, its plugins, its start-up hooks and its reporting code no longer works, because pytest comes
from files that exist in the container only while the verifier runs. A fully clean verifier needs a separate container, which Harbor does not offer.
The network inside the task container is open (`docs/seal_check/`).

Difficulty labels rest on few runs and two models, so they are rough.
Only click was run end to end; other repositories need only a settings file (`repos/<name>.toml`) but we have not generated tasks for them.
