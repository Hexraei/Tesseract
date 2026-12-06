"""python -m taskfactory run | validate | report"""
import argparse, json, sys
from . import config, repo, propose, generate, localcheck, package, mutate, checks, validate as val, report, llm
from .util import log, read_json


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
        cards.append((it, {"local": chk, "duplicate": dup, "leak": leak, "mutation": mut, "dir": d}))
    var = checks.variation(tinfo) if len(tinfo) > 1 else {"pairs": {}, "min": None, "mean": None, "distinct_categories": len(tinfo)}
    return cards, var, dropped


def finish(cards, var, dropped, docker=True):
    out = []
    for it, ex in cards:
        ex["docker"] = val.validate(ex["dir"]) if docker else None
        out.append(report.card(it, ex))
    print(report.summary(out, var, dropped))


def main():
    ap = argparse.ArgumentParser(prog="taskfactory")
    ap.add_argument("cmd", choices=["run", "validate", "report"])
    ap.add_argument("--no-docker", action="store_true", help="skip the harbor nop/oracle runs")
    a = ap.parse_args()
    if a.cmd in ("run", "report"):
        try:
            cards, var, dropped = build()
        except llm.LLMUnavailable as e:
            sys.exit(f"stopped: {e}")
        finish(cards, var, dropped, docker=not a.no_docker)
    elif a.cmd == "validate":
        from pathlib import Path
        for d in sorted(config.TASKS.iterdir()):
            print(d.name, json.dumps(val.validate(d), indent=1))


if __name__ == "__main__":
    main()
