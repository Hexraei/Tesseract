"""Step 1 and 2: pin the target repository at a release tag and summarise what it already contains."""
import ast
from pathlib import Path

from . import config
from .util import log, run, write_json


def prepare():
    clone = config.WORK / config.NAME
    if not clone.exists():
        config.WORK.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "-q", config.REPO_URL, str(clone)], check=True, timeout=600)
    run(["git", "fetch", "-q", "--tags", "origin"], cwd=clone, check=True)
    run(["git", "checkout", "-q", "--detach", config.BASE_TAG], cwd=clone, check=True)
    sha = run(["git", "rev-parse", "HEAD"], cwd=clone, check=True).stdout.strip()
    assert len(sha) == 40
    log(f"{config.NAME} {config.BASE_TAG} = {sha}")
    return clone, sha


def analyze(clone):
    """Public API surface and test layout, used in the proposer prompt and the duplicate check."""
    modules = {}
    for f in sorted((Path(clone) / config.SRC).glob("*.py")):
        tree = ast.parse(f.read_text())
        names = []
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_"):
                names.append(n.name)
                if isinstance(n, ast.ClassDef):
                    names += [f"{n.name}.{m.name}" for m in n.body
                              if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
        modules[f"{config.SRC}/{f.name}"] = {"lines": len(f.read_text().splitlines()), "public": names}
    tests = sorted(p.name for p in (Path(clone) / "tests").glob("test_*.py"))
    summary = {"modules": modules, "test_files": tests}
    write_json(config.OUT / "analysis.json", summary)
    return summary
