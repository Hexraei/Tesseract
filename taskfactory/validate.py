"""Official validation in Docker with the Harbor CLI, using the organisers' exact commands."""
import glob
import os
import shutil
import time
from pathlib import Path

from . import config
from .util import run, write


def harbor_ready():
    if not shutil.which("harbor"):
        return "harbor CLI not on PATH"
    if not shutil.which("docker"):
        return "docker not installed"
    if run(["docker", "info"]).returncode:
        return "docker daemon not reachable for this user"
    return None


def reward_of(outdir):
    files = sorted(glob.glob(f"{outdir}/**/verifier/reward.txt", recursive=True), key=os.path.getmtime)
    if not files:
        return None
    try:
        return float(Path(files[-1]).read_text().strip())
    except ValueError:
        return None


def harbor(task_dir, agent, tag):
    out = config.LOGS / task_dir.name / f"{agent}-{tag}"
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["harbor", "run", "-p", str(task_dir), "-a", agent, "-k", "1", "-o", str(out), "--no-delete", "-y"]
    t = time.time()
    p = run(cmd, timeout=3000)
    write(out / "harbor_stdout.txt", p.stdout + "\n--- stderr ---\n" + p.stderr)
    return {"reward": reward_of(out), "seconds": round(time.time() - t), "log": str(out), "exit": p.returncode}


def validate(task_dir, repeats=config.FLAKY_RUNS):
    why = harbor_ready()
    if why:
        return {"ran": False, "reason": why}
    nop = harbor(task_dir, "nop", "1")
    oracle = [harbor(task_dir, "oracle", str(i + 1)) for i in range(repeats)]
    rewards = [o["reward"] for o in oracle]
    return {"ran": True, "nop": nop, "oracle_runs": oracle,
            "nop_ok": nop["reward"] == 0.0, "oracle_ok": all(r == 1.0 for r in rewards),
            "oracle_stable": len(set(rewards)) == 1}
