"""python3 docs/instruction_audit.py   For every shipped task a model reads instruction.md, the feature tests and the reference patch, and lists what the tests
or the patch need that the instruction does not say. Output: docs/instruction_audit/<task>.json and a summary table. A model's opinion, not a gate."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
from taskfactory import llm  # noqa: E402

SYSTEM = ("You audit a coding task for fairness. A solver sees only the instruction and the library source. The solver is scored by hidden tests, and by the "
          "library's existing tests. Be strict and concrete. Answer with one JSON object only.")
TASKS = re.findall(r'\("([^"]+)", "([^"]+)"\)', Path("docs/make_table.py").read_text())
out = Path("docs/instruction_audit")
out.mkdir(exist_ok=True)
rows = []
for run, t in TASKS:
    d = Path(run, "tasks", t)
    test = next((d / "tests").glob("test_feature_*.py")).read_text()
    prompt = (f"INSTRUCTION:\n{(d / 'instruction.md').read_text()}\n\nHIDDEN FEATURE TESTS:\n{test}\n\nREFERENCE PATCH:\n{(d / 'solution/solution.patch').read_text()}\n\n"
              "Find requirements that a solver could not know from the instruction alone, such as: a name, signature, argument order, exact message or return value a "
              "test asserts but the instruction does not state; behaviour the instruction states differently from what the tests check; and a constraint the patch obeys "
              "that the existing click tests enforce but the instruction does not mention (for example how a module may be imported). "
              'Answer as JSON: {"unstated": [{"what": "...", "where": "test name or patch line"}], "verdict": "fair" or "unfair", "reason": "one sentence"}. '
              'Use "unfair" only if a careful solver who follows the instruction exactly would still fail.')
    try:
        text = llm.complete(SYSTEM, prompt, tag=f"audit:{t}")
    except Exception as e:   # noqa: BLE001
        rows.append((t, "no answer", str(e)[:80]))
        continue
    m = re.search(r"\{.*\}", text, re.S)
    try:
        res = json.loads(m.group(0)) if m else {"verdict": "unparsed", "raw": text[:500]}
    except json.JSONDecodeError:
        res = {"verdict": "unparsed", "raw": text[:500]}
    (out / f"{t}.json").write_text(json.dumps(res, indent=1))
    rows.append((t, res.get("verdict"), f"{len(res.get('unstated', []))} item(s): {res.get('reason', '')}"[:160]))
    print(t, rows[-1][1:], flush=True)
