"""python3 docs/variation_check.py <candidate task dirs>   Pair distance of each candidate to every shipped task (bar: 0.5)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
from taskfactory import checks, mutate  # noqa: E402

src = Path("docs/make_table.py").read_text()
SHIPPED = [f"{r}/tasks/{t}" for r, t in re.findall(r'\("([^"]+)", "([^"]+)"\)', src)]


def info(d):
    run, tid = d.split("/tasks/")[0], d.split("/")[-1]
    s = json.loads(Path(run + "/specs.json").read_text())
    spec = {x["id"]: x for x in (s["chosen"] if isinstance(s, dict) else s)}[tid]
    patch = Path(d, "solution/solution.patch").read_text()
    return {"id": tid, "category": spec["category"], "files": list(mutate.added_lines(patch).keys()),
            "symbols": spec["new_symbols"], "tests": json.loads(Path(d, "tests/fail_to_pass.json").read_text())}


base = [info(d) for d in SHIPPED]
for c in sys.argv[1:]:
    ci = info(c)
    pairs = checks.variation(base + [ci])["pairs"]
    mine = {k: v for k, v in pairs.items() if ci["id"] in k}
    low = min(mine.items(), key=lambda kv: kv[1])
    print(f"{ci['id']}: closest {low[0]} = {low[1]}  {'OK' if low[1] >= 0.5 else 'TOO CLOSE (<0.5)'}")
