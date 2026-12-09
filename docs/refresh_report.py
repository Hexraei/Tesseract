"""python3 docs/refresh_report.py   Rewrites the count-dependent sections of REPORT.md from the run folders, the report cards and cache/."""
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
from taskfactory import checks, mutate  # noqa: E402

TASKS = re.findall(r'\("([^"]+)", "([^"]+)"\)', Path("docs/make_table.py").read_text())
VAL = {t for _, t in TASKS}
OLD_GEN = {"dynamic_shell_completion": "gemini-3.5-flash", "enum_param_type": "gemini-3.5-flash", "typed_context_object": "nemotron-3-ultra-550b-a55b",
           "completion_item_hidden": "minimax-m3.1-flash", "custom_help_sections": "minimax-m3.1-flash", "runner_assert_exit_code_helper": "minimax-m3.1-flash"}
RUNMODEL = {"runs/out_n1": "nemotron-3-ultra-550b-a55b", "runs/out_q": "gemini-3.5-flash", "runs/out_v": "gemini-3.5-flash"}   # the three older runs of one task
VARIATION_NOTE = {"get_cache_dir_helper": "fairness: the Windows test patches WIN on POSIX and asserts backslash paths and a home fallback that the instruction does not state; weak 0.22, strong 0.00",
                  "typed_context_object": "fairness: test_set_typed_obj_raises_type_error_on_mismatch asserts the exact text 'Object is of type Other, expected Config', which the instruction never states (it says only TypeError); a solver following the instruction cannot reach 8/8",
                  "runner_assert_exit_code_helper": "fairness: 5 of 8 feature tests assert exact message wording ('Expected exit code 0, got 2.', '--- stdout ---', the section order) that the instruction does not state; it says only that the message contains the exit code and the streams",
                  "case_insensitive_choice_type": "fairness: tests assert wording and formats the instruction does not state ('Invalid value: ...', 'Choose from', the metavar '[Red|Green|Blue]', the repr); a solver following the text cannot match them",
                  "truncate_text_helper": "clarity: the instruction does not say the helper must import unicodedata inside the function; a module-level import breaks tests/test_imports.py::test_light_imports, so solvers that follow the instruction as written score 0.0 (weak 2 of 3 runs, strong 1 of 3)",
                  "completion_item_append_space": "variation: distance 0.429 to completion_item_hidden, under 0.5",
                  "completion_item_description": "variation: distance 0.444 to completion_item_hidden, under 0.5",
                  "completion_item_descriptions": "variation: distance 0.458 to completion_item_hidden, under 0.5",
                  "help_show_defaults": "variation: distance 0.473 to custom_help_sections, under 0.5",
                  "help_width_envvar": "variation: distance 0.485 to help_options_ordering, under 0.5"}


def card(run, t):
    return json.loads(Path(f"{run}/reports/{t}.json").read_text())


def spec(run, t):
    s = json.loads(Path(run + "/specs.json").read_text())
    return {x["id"]: x for x in (s["chosen"] if isinstance(s, dict) else s)}[t]


# cache: answers per task id
gen, solve, models, tot = {}, {}, {}, {"generate": 0, "solve": 0, "propose": 0, "redteam": 0, "other": 0}
for f in glob.glob("cache/*.json"):
    c = json.loads(Path(f).read_text())
    tag = c.get("tag", "")
    m = re.match(r"generate:(.+):(\d+)$", tag)
    s = re.match(r"solve:[^:]+:([^:]+):", tag)
    if m:
        gen[m[1]] = gen.get(m[1], 0) + 1
        models.setdefault(m[1], set()).add(c["model"].split("/")[-1])
        tot["generate"] += 1
    elif tag.startswith("solve:"):
        tot["solve"] += 1
        if s:
            solve[s[1]] = solve.get(s[1], 0) + 1
    elif tag.startswith("propose"):
        tot["propose"] += 1
    elif tag.startswith("redteam"):
        tot["redteam"] += 1
    else:
        tot["other"] += 1

# every run: validated, flagged, dropped
seen, drop = {}, {}
for d in sorted(glob.glob("runs/out*")) + ["out"]:
    f = d + "/reports/summary.json"
    if not os.path.exists(f):
        continue
    s = json.loads(Path(f).read_text())
    for t in s.get("tasks", []):
        seen.setdefault(t["task"], []).append((d, t))
    for x in s.get("dropped", []):
        drop.setdefault(x["id"], []).append((d, x["reason"].splitlines()[0]))
flag = sorted(k for k in seen if k not in VAL)
dropped = sorted(k for k in drop if k not in VAL and k not in seen)

infos = []
for r, t in TASKS:
    sp = spec(r, t)
    p = Path(r, "tasks", t)
    infos.append({"id": t, "category": sp["category"], "files": list(mutate.added_lines((p / "solution/solution.patch").read_text()).keys()),
                  "symbols": sp["new_symbols"], "tests": json.loads((p / "tests/fail_to_pass.json").read_text())})
var = checks.variation(infos)
closest = sorted(var["pairs"].items(), key=lambda kv: kv[1])[:5]

table = subprocess.run([sys.executable, "docs/make_table.py"], capture_output=True, text=True, check=True).stdout.strip()
rows = ["| Task | Category | Feature tests | Mutation killed | nop | oracle (3 runs) | Generator model | Task folder |", "|---|---|---|---|---|---|---|---|"]
for r, t in TASKS:
    c = card(r, t)
    dk = json.loads(Path(f"{r}/reports/docker_{t}.json").read_text())
    dk = {"nop_reward": dk["nop"]["reward"], "oracle_rewards": [o["reward"] for o in dk["oracle_runs"]]}
    rows.append(f"| {t} | {c['category']} | {len(infos[[i['id'] for i in infos].index(t)]['tests'])} | {c['mutation']['killed']}/{c['mutation']['mutants']} | "
                f"{dk['nop_reward']} | {', '.join(str(o) for o in dk['oracle_rewards'])} | "
                f"{OLD_GEN.get(t) or ', '.join(sorted(models.get(t, {'nemotron-3-ultra-550b-a55b'})))} | `{r}/tasks/{t}` |")

fl = ["| Task | Run | Model | Result | Reason |", "|---|---|---|---|---|"]
for t in flag:
    for d, c in seen[t]:
        df = Path(f"{d}/reports/docker_{t}.json")
        if not df.exists():
            continue
        dk = json.loads(df.read_text())
        if "nop" not in dk:
            continue
        dk = {"nop_reward": dk["nop"]["reward"], "oracle_rewards": [o["reward"] for o in dk["oracle_runs"]]}
        mu = c["mutation"]
        res = (f"nop {dk['nop_reward']}, oracle {', '.join(str(o) for o in dk['oracle_rewards'])}, "
               f"leak {'pass' if c['leak_check']['ok'] else 'FAIL'}, mutation {mu['killed']}/{mu['mutants']}")
        why = []
        if not c["leak_check"]["ok"]:
            why.append("leak check failed: " + "; ".join(c["leak_check"]["problems"])[:120])
        if mu["kill_rate"] is None:
            why.append("patch too small: 0 mutants, kill rate not measurable")
        elif mu["kill_rate"] < 0.7:
            why.append(f"mutation {mu['killed']}/{mu['mutants']} = {mu['kill_rate']:.2f}, under 0.70")
        if t in VARIATION_NOTE:
            why.append(VARIATION_NOTE[t])
        fl.append(f"| {t} | {d} | {RUNMODEL.get(d) or ', '.join(sorted(models.get(t, {'?'})))} | {res} | {'; '.join(why) or '?'} |")

dr = ["| Task | Model answers recorded | Models tried | Last reason |", "|---|---|---|---|"]
for t in dropped:
    dr.append(f"| {t} | {gen.get(t, 0)} | {', '.join(sorted(models.get(t, [])))} | {drop[t][-1][1][:170]} |")

cost = ["| Task | Generation calls (all attempts) | Blind-solver calls |", "|---|---|---|"]
for _, t in TASKS:
    cost.append(f"| {t} | {gen.get(t, 0)} | {solve.get(t, 0)} |")

RESCORE = {"dynamic_shell_completion": (8, 8), "typed_context_object": (9, 11), "enum_param_type": (9, 11), "completion_item_hidden": (7, 7),
           "custom_help_sections": (4, 5), "runner_assert_exit_code_helper": (9, 9)}   # the re-score run of the first six, with statement deletion
mut = ["| Task | Killed / mutants | Kill rate |", "|---|---|---|"]
for r, t in TASKS:
    k, n = RESCORE[t] if t in RESCORE else (card(r, t)["mutation"]["killed"], card(r, t)["mutation"]["mutants"])
    mut.append(f"| {t} | {k}/{n} | {k / n:.2f} |")

md = Path("REPORT.md").read_text()
head, *secs = re.split(r"\n(?=## )", md)
out = {}
for s in secs:
    out[s.split("\n", 1)[0]] = s


def body(title, new):
    k = next(k for k in out if k.startswith(title))
    out[k] = k + "\n\n" + new.strip() + "\n"


body("## Counts", f"""- Validated, all gates pass: **{len(VAL)}**
- Passed Harbor but rejected by our own gates, not counted: **{len(flag)}** distinct task(s)
- Dropped, no candidate passed: **{len(dropped)}**
- Distinct candidate ids tried by the factory: **{len(VAL) + len(flag) + len(dropped)}** (the same idea sometimes came back under another id, so this overstates distinct ideas)
- Recorded model calls in `cache/`: {sum(tot.values())} ({tot['generate']} generation, {tot['solve']} solver, {tot['propose']} proposal, {tot['redteam']} red team)

Mutation scores below are the ones each run recorded. Statement deletion was added to the mutation operators after the first six tasks; those six were re-scored with it
and all stay at or above 0.80 (see "Mutation re-score"). Tasks 7 to 18 (of which 4 were later dropped for fairness or clarity) were generated after that and are scored with it from the start.""")
body("## Validated tasks", "\n".join(rows) + f"""

Variation across the validated tasks (pipeline's own score, `checks.variation`: distance on files touched, category, new identifiers and test-name words; pass mark 0.5):
minimum pair distance **{var['min']}**, mean **{var['mean']}**, **{var['distinct_categories']}** distinct categories. Closest pairs: {'; '.join(f'{k} {v}' for k, v in closest)}.
Reproduce with `python3 docs/variation_check.py <task dir>` (each candidate against every shipped task).""")
body("## Clarity, difficulty and tamper results", table + """

Weak solver = minimax-m3.1-flash, strong = nemotron-3-ultra; mean reward over 3 runs each (n=3), each seeing only `instruction.md` and a source
excerpt. Tag: weak passes half the runs = easy; else strong passes half = medium; else hard. Three runs is a small sample. Some 0.0 runs are solver
slips (edits that did not apply, or click left unable to import; see `notes` in each report card), so a 0.0 does not always mean an unclear
instruction; `runner_assert_exit_code_helper` fails mostly on edit format. `option_aliases`: all three weak runs broke the `test_abort_interrupt` tests (counted as regressions).
Tamper: fifteen wrong solutions per task (empty, package-breaking, test-rewriting, a forcing conftest hook, forged PASSED output, a sitecustomize hook, a root-level conftest hook,
a pytest plugin installed into the environment, a sitecustomize hook written into site-packages, pytest's `__main__` replaced, pytest's reporting code edited, a committed conftest, a `pytest.py` shadowing pytest, a correct patch that also asks for a stack frame, a hook that writes the reward file); all 210 scored 0.0 (`docs/DESIGN.md`, `REPORT_tamper.json`).
`option_default_factory` has only 3 mutants (3 of 3 caught): a small sample, so its 100% kill rate says little.""")
body("## Passed Harbor, rejected", "\n".join(fl))
body("## Mutation re-score", "Rates as recorded on the final packages (`taskfactory/mutate.py`, operator `drop_call`: a call statement on an added line becomes a no-op).\n\n" + "\n".join(mut))
body("## Dropped candidates", "\n".join(dr))
body("## Cost per task", f"""All model calls used free tiers (NVIDIA NIM and Google AI Studio keys), so the money spent was $0. In free-tier calls, counted from the recorded
answers in `cache/` by the task name in each call's tag (earlier calls from before tags carried the task name are not attributed, so these are lower bounds):

""" + "\n".join(cost) + f"""

Generation counts include attempts on that task that were repaired or retried with a different salt. Overall the cache holds {sum(tot.values())} recorded calls: {tot['generate']} generation, {tot['solve']} solver, {tot['propose']} proposal, {tot['redteam']} red team.
Harbor validation, mutation testing and tamper runs call no model. Token counts were not recorded, so no dollar price is computed.""")
k = next(k for k in out if k.startswith("## Known limits"))
out[k] = out[k].replace("rest on 2 runs per model", "rest on 3 runs per model")
Path("REPORT.md").write_text(head + "\n\n" + "\n".join(out.values()))
print("REPORT.md refreshed:", len(VAL), "validated,", len(flag), "flagged,", len(dropped), "dropped")
