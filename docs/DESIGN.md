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

## Twelve tamper variants per task, all must score 0.0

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

All 19 shipped tasks held all 12: 228 of 228 scored 0.0. Four of the twelve were found by attacking. Each scored **1.0** on the verifier of the day, and each is fixed:

- `env-plugin-pass`: a pytest plugin installed into the environment. Fix: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (and `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` removed).
- `site-hook-pass`: a `sitecustomize.py` in site-packages. Fix: pytest runs with `python -S` (no `site` module, so no start-up hooks).
- `pytest-main-replace`: `pytest/__main__.py` replaced. Found by reading an attack a model wrote, not from our own list. Fix: pytest now comes from wheels in `tests/vendor` that Harbor mounts only when the verifier runs;
  the pytest in site-packages is not on the path. The wheels are the exact versions the image installs (pytest 9.2.0, pluggy 1.7.0, iniconfig 2.3.1, packaging 26.4, pygments 2.21.0), all pure Python.
- `pytest-source-patch` (editing pytest's reporting code) was a documented limit until that same change; it scores 0.0 now. `site-hook-reward` is blocked by running the verifier script itself with `python -S`.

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

For every shipped task, `nop` was run once and `oracle` three times: nop 0.0 and oracle 1.0, 1.0, 1.0 on all 19 tasks, identical across runs
(`docker_<task>.json` in each report folder). A task with a flaky oracle would be dropped by this check. Solver scores are different: they come from
model calls and vary, which is why each is the mean of 3 runs and the table lists n.

## What this does not protect against

The verifier runs in the same container as the solution, so a solution running as root can still change anything the verifier starts from: the Python interpreter, the
standard library, `git`, `cp`, `bash` or the `python` command on the path. We have not tried those and do not claim they are stopped. What we did try is listed in the
table above and in `REPORT.md` ("Red team: holes found and fixed"): editing pytest, its plugins, its start-up hooks and its reporting code no longer works, because pytest comes
from files that exist in the container only while the verifier runs. A fully clean verifier needs a separate container, which Harbor does not offer.
The network inside the task container is open (`docs/seal_check/`).

Difficulty labels rest on few runs and two models, so they are rough.
Only click was run end to end; other repositories need only a settings file (`repos/<name>.toml`) but we have not generated tasks for them.
