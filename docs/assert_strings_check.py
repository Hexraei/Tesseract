"""python3 docs/assert_strings_check.py   Lists string literals that a feature test asserts on (assert ... in/==, pytest.raises match=) which do not appear in instruction.md.
A literal the solver cannot read anywhere is a requirement it has to guess."""
import ast
import re
import sys
from pathlib import Path

TASKS = re.findall(r'\("([^"]+)", "([^"]+)"\)', Path("docs/make_table.py").read_text())
for run, t in TASKS:
    d = Path(run, "tasks", t)
    instr = (d / "instruction.md").read_text()
    norm = re.sub(r"\s+", " ", instr).lower()
    tree = ast.parse(next((d / "tests").glob("test_feature_*.py")).read_text())
    missing = []
    for node in ast.walk(tree):
        lits = []
        if isinstance(node, ast.Assert):
            lits = [n.value for n in ast.walk(node.test) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        elif isinstance(node, ast.Call):
            lits = [kw.value.value for kw in node.keywords if kw.arg == "match" and isinstance(kw.value, ast.Constant)]
        for s in lits:
            s2 = re.sub(r"\s+", " ", s).strip().lower()
            if len(s2) >= 6 and any(c.isalpha() for c in s2) and s2 not in norm and s not in instr:
                missing.append(s[:70])
    print(f"{t}: {len(missing)} asserted string(s) not in the instruction" + ("" if not missing else ": " + " | ".join(repr(m) for m in missing[:6])))
