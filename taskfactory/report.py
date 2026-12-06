"""Report card per task and a summary table. A check that was not run is shown as 'not run', never as a pass."""
from . import config
from .util import write, write_json


def mark(v):
    return "not run" if v is None else ("pass" if v else "FAIL")


def card(item, extras):
    s = item["spec"]
    local = extras["local"]
    docker = extras.get("docker") or {"ran": False}
    mut = extras["mutation"]
    c = {
        "task": s["id"], "title": s["title"], "category": s["category"],
        "attempts_used": len(item["attempts"]),
        "local_precheck": {"feature_tests": len(local["fail_to_pass"]), "fail_before_pass_after": True,
                           "existing_tests_unbroken": True},
        "duplicate_check": extras["duplicate"],
        "leak_check": extras["leak"],
        "mutation": {k: mut[k] for k in ("mutants", "killed", "kill_rate")},
        "mutation_ok": None if mut["kill_rate"] is None else mut["kill_rate"] >= config.MIN_MUTATION_KILL,
        "docker": ({"nop_reward": docker["nop"]["reward"], "oracle_rewards": [o["reward"] for o in docker["oracle_runs"]],
                    "nop_ok": docker["nop_ok"], "oracle_ok": docker["oracle_ok"], "oracle_stable": docker["oracle_stable"]}
                   if docker.get("ran") else {"ran": False, "reason": docker.get("reason", "not run")}),
    }
    write_json(config.REPORTS / f"{s['id']}.json", c)
    return c


def summary(cards, variation, dropped):
    rows = ["| Task | Category | Local pre-check | Dup check | Leak check | Mutation kill | nop = 0 | oracle = 1 x3 |",
            "|---|---|---|---|---|---|---|---|"]
    for c in cards:
        d = c["docker"]
        nop = mark(d.get("nop_ok")) if "nop_ok" in d else "not run"
        orc = (mark(d["oracle_ok"] and d["oracle_stable"])) if "oracle_ok" in d else "not run"
        mu = c["mutation"]
        rows.append(f"| {c['task']} | {c['category']} | pass | {mark(c['duplicate_check']['ok'])} | "
                    f"{mark(c['leak_check']['ok'])} | {mu['killed']}/{mu['mutants']} | {nop} | {orc} |")
    md = ["# Tesseract run report", "", f"Base: click {config.BASE_TAG}. Pass marks (proposed): mutation kill rate >= "
          f"{config.MIN_MUTATION_KILL}, pair distance >= {config.MIN_PAIR_DISTANCE}, oracle stable over "
          f"{config.FLAKY_RUNS} runs.", "", *rows, "",
          f"Variation: min pair distance {variation['min']}, mean {variation['mean']}, "
          f"{variation['distinct_categories']} distinct categories.", ""]
    if dropped:
        md += ["Dropped candidates (rejected by the pipeline, not hand-fixed):", ""] + [
            f"- {d['id']}: {d['reason']}" for d in dropped] + [""]
    write(config.REPORTS / "REPORT.md", "\n".join(md))
    write_json(config.REPORTS / "summary.json", {"tasks": cards, "variation": variation, "dropped": dropped})
    return "\n".join(md)
