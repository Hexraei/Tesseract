"""python -m taskfactory run | validate | report | measure | tamper"""
import argparse
import json
import os
import signal
import sys
from pathlib import Path

from . import checks, clarity, config, difficulty, generate, llm, localcheck, mutate, package, propose, repo, report, solver, tamper
from . import validate as val
from .util import log, read_json, write_json


def build():
    clone, sha = repo.prepare()
    analysis = repo.analyze(clone)
    p2p = localcheck.baseline(clone)
    log(f"{len(p2p)} existing tests pass at base")
    specs = propose.propose(clone, analysis)
    items, dropped = [], []
    for spec in specs:
        it = generate.generate(clone, spec, p2p)
        if it["gen"] is None:
            dropped.append({"id": spec["id"], "reason": "no candidate passed the checks: " + it["attempts"][-1]["result"][:200]})
        else:
            items.append(it)
    cards, tinfo = [], []
    for it in items:
        d = package.package(it, sha, p2p)
        chk = it["check"]
        leak = checks.leak_check(it["gen"]["instruction"], chk["patch"])
        mut = mutate.mutation_score(chk["workdir"], chk["patch"], chk["fail_to_pass"])
        dup = {"ok": True, "checked": it["spec"]["new_symbols"], "against": [config.BASE_TAG, "upstream main"]}
        tinfo.append({"id": it["spec"]["id"], "category": it["spec"]["category"],
                      "files": list(mutate.added_lines(chk["patch"]).keys()), "symbols": it["spec"]["new_symbols"],
                      "tests": chk["fail_to_pass"]})
        task = {"id": it["spec"]["id"], "instruction": it["gen"]["instruction"], "files": it["spec"]["files"],
                "anchors": it["spec"].get("anchors", []), "test_file": it["gen"]["test_file"],
                "fail_to_pass": chk["fail_to_pass"]}
        cards.append((it, {"local": chk, "duplicate": dup, "leak": leak, "mutation": mut, "dir": d,
                           "clarity": clarity.run(clone, task, p2p), "difficulty": difficulty.run(clone, task, p2p)}))
    var = checks.variation(tinfo) if len(tinfo) > 1 else {"pairs": {}, "min": None, "mean": None, "distinct_categories": len(tinfo)}
    return cards, var, dropped


def finish(cards, var, dropped, docker=True):
    out = []
    for it, ex in cards:
        saved = config.REPORTS / f"docker_{it['spec']['id']}.json"
        if docker:
            ex["docker"] = val.validate(ex["dir"])
            write_json(saved, ex["docker"])
        else:
            ex["docker"] = read_json(saved) if saved.exists() else None   # results of an earlier `validate`
        out.append(report.card(it, ex))
    print(report.summary(out, var, dropped))


def main():
    ap = argparse.ArgumentParser(prog="taskfactory")
    ap.add_argument("cmd", choices=["run", "validate", "report", "measure", "tamper", "redteam"])
    ap.add_argument("--task", action="append", help="validate / measure: a task directory or task id (repeatable)")
    ap.add_argument("--no-docker", action="store_true", help="skip the harbor nop/oracle runs")
    a = ap.parse_args()
    signal.signal(signal.SIGINT, signal.SIG_DFL)  # background launches leave SIGINT ignored; click interrupt tests then fail
    if a.cmd in ("run", "report"):
        try:
            cards, var, dropped = build()
        except llm.LLMUnavailable as e:
            sys.exit(f"stopped: {e}")
        finish(cards, var, dropped, docker=(a.cmd == "run" and not a.no_docker))
    elif a.cmd == "validate":
        named = [Path(t) if Path(t).is_dir() else config.TASKS / t for t in a.task or []]
        dirs = named or sorted(config.TASKS.iterdir())
        for d in dirs:
            if not (d / "task.toml").exists():
                sys.exit(f"not a task directory: {d}")
            r = val.validate(d)
            write_json(config.REPORTS / f"docker_{d.name}.json", r)   # picked up by `report` and `run --no-docker`
            print(d.name, json.dumps(r, indent=1))
    elif a.cmd == "tamper":
        for t in a.task or []:
            r = tamper.tamper(t)
            write_json(Path(t).parent.parent / "reports" / f"tamper_{r['task']}.json", r)
            print(json.dumps(r))
    elif a.cmd == "redteam":
        from . import redteam
        redteam.run(a.task or [], os.environ["TF_REDTEAM_MODELS"].split(","), int(os.environ.get("TF_REDTEAM_RUNS", "2")))
    elif a.cmd == "measure":
        measure(a.task or sorted(str(p) for p in config.TASKS.iterdir()))


if __name__ == "__main__":
    main()


def measure(task_dirs):
    """Clarity and difficulty for finished task packages; results go into each task's report card (reports/<id>.json)."""
    # A process started in the background inherits SIGINT as ignored, and click's interrupt tests then fail for any solver
    # attempt. Restore the default so a regression reported here is a real one.
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    clone, _ = repo.prepare()
    # An unchanged base tree, run under this process's own conditions: a test that does not pass there cannot be a solver's regression.
    _, res = localcheck.pytest(localcheck.fresh_tree(clone, "measure-base"), ["tests"])
    base_ok = {t for t, v in res.items() if v == "PASSED"}
    for d in map(Path, task_dirs):
        t = d / "tests"
        patch = (d / "solution" / "solution.patch").read_text()
        # the anchors (definitions the solver is shown) come from the run's spec, as in `run`
        spec = next(s for s in read_json(d.parent.parent / "specs.json")["chosen"] if s["id"] == d.name)
        task = {"id": d.name, "instruction": (d / "instruction.md").read_text(), "anchors": spec.get("anchors", []),
                "files": list(mutate.added_lines(patch).keys()),
                "test_file": next(t.glob("test_feature_*.py")).read_text(),
                "fail_to_pass": json.loads((t / "fail_to_pass.json").read_text())}
        p2p_all = json.loads((t / "pass_to_pass.json").read_text())
        p2p = [x for x in p2p_all if x in base_ok]
        card_path = d.parent.parent / "reports" / f"{d.name}.json"
        c = read_json(card_path)
        extra = [m for m in os.environ.get("TF_EXTRA_MODELS", "").split(",") if m]
        if extra:    # extra solver models only: add them to the card, leave the clarity and difficulty entries as they are
            runs = int(os.environ.get("TF_DIFFICULTY_RUNS", "3"))
            for m in extra:
                rs = [solver.attempt(clone, task, p2p, m, i, runs, label="extra") for i in range(runs)]
                notes = [r["note"][:160] for r in rs if r["note"]]
                c.setdefault("extra_solvers", {})[m] = {"rewards": [r["reward"] or 0.0 for r in rs], "notes": notes}
            write_json(card_path, c)
            log(f"extra solvers {d.name}: {c['extra_solvers']}")
            continue
        cl, df = clarity.run(clone, task, p2p), difficulty.run(clone, task, p2p)
        c["clarity"], c["difficulty"] = report.clarity_entry(cl), report.difficulty_entry(df)
        c["measure_excluded_tests"] = [x for x in p2p_all if x not in base_ok]   # did not pass on the unchanged base in this run
        write_json(card_path, c)
        log(f"measured {d.name}: clarity {c['clarity'].get('score', 'not run')}, difficulty {c['difficulty'].get('tag', 'not run')}")
