"""Difficulty tag from real solver results (optional). Needs TF_WEAK_MODEL and TF_STRONG_MODEL (model names on the same
provider and key). Each solves the task from instruction.md only. The tag comes from how often each one passes.
Proposed thresholds (ours, not the organisers'): weak model passes at least half the runs -> easy; else strong passes at
least half -> medium; else hard. With few runs this is a rough label and the report says how many runs it rests on."""
import os

from . import solver


def enabled():
    return bool(os.environ.get("TF_WEAK_MODEL") and os.environ.get("TF_STRONG_MODEL"))


def run(clone, task, p2p):
    if not enabled():
        return {"ran": False, "reason": "TF_WEAK_MODEL / TF_STRONG_MODEL not set"}
    n = int(os.environ.get("TF_DIFFICULTY_RUNS", "2"))
    out = {"ran": True, "runs_per_model": n}
    for name, env in (("weak", "TF_WEAK_MODEL"), ("strong", "TF_STRONG_MODEL")):
        model = os.environ[env]
        runs = [solver.attempt(clone, task, p2p, model, i, n, label=name) for i in range(n)]
        done = [r for r in runs if r["reward"] is not None]
        if not done:
            return {"ran": False, "reason": f"{name} solver gave no result: {runs[0]['note']}", "runs": runs}
        out[name] = {"model": model, "pass_rate": round(sum(r["reward"] >= 1.0 for r in done) / len(done), 3),
                     "mean_reward": round(sum(r["reward"] for r in done) / len(done), 3),
                     "rewards": [r["reward"] for r in done], "notes": [r["note"][:160] for r in done if r["note"]]}
    w, s = out["weak"]["pass_rate"], out["strong"]["pass_rate"]
    out["tag"] = "easy" if w >= 0.5 else ("medium" if s >= 0.5 else "hard")
    return out
