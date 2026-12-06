"""Clarity solver (optional, TF_CLARITY=1). A second model sees only instruction.md and a source excerpt and must write
the change. If its change passes the feature tests and the old tests, the instruction was clear enough.
Reported as measured. A low score can mean an unclear instruction, tests that check unstated details, or a weak solver."""
import os

from . import solver


def enabled():
    return os.environ.get("TF_CLARITY") == "1"


def run(clone, task, p2p):
    if not enabled():
        return {"ran": False, "reason": "TF_CLARITY not set to 1"}
    model = os.environ.get("TF_CLARITY_MODEL") or None     # default: same model as the generator
    n = int(os.environ.get("TF_CLARITY_RUNS", "1"))
    runs = [solver.attempt(clone, task, p2p, model, i, n, label="clarity") for i in range(n)]
    done = [r for r in runs if r["reward"] is not None]
    if not done:
        return {"ran": False, "reason": runs[0]["note"] or "no result", "runs": runs}
    score = sum(r["reward"] for r in done) / len(done)
    return {"ran": True, "model": runs[0]["model"], "runs": runs, "score": round(score, 3),
            "clear": score >= 1.0, "note": "solver saw instruction.md and a source excerpt only"}
