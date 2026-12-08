"""Mutation testing of the feature tests. Small deliberate bugs are put into the lines the reference patch
added. A good test set fails on them ("killed"). Survivors can be equivalent mutants, so the kill rate
is reported as it is and not forced up."""
import ast
import re
from pathlib import Path

from . import localcheck

CMP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE,
       ast.LtE: ast.Gt, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}


def added_lines(patch):
    """{file: set(line numbers)} of lines the patch adds."""
    out, cur, n = {}, None, 0
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            cur = line[6:]
            out[cur] = set()
        elif line.startswith("@@"):
            n = int(re.search(r"\+(\d+)", line).group(1)) - 1
        elif cur and line.startswith("+") and not line.startswith("+++"):
            n += 1
            out[cur].add(n)
        elif cur and not line.startswith("-"):
            n += 1
    return out


def candidates(tree, lines):
    docstrings = {id(n.body[0].value) for n in ast.walk(tree)
                  if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module)) and n.body
                  and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant)}
    c = []
    for node in ast.walk(tree):
        ln = getattr(node, "lineno", None)
        if ln not in lines:
            continue
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in CMP:
            c.append((node, "compare"))
        elif isinstance(node, ast.BoolOp):
            c.append((node, "boolop"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            c.append((node, "not"))
        elif isinstance(node, ast.Constant) and id(node) not in docstrings:
            if isinstance(node.value, (bool, int)) or (
                    isinstance(node.value, str) and node.value):
                c.append((node, "const"))
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            c.append((node, "drop_call"))      # statement deletion: the call is replaced by a no-op
        elif isinstance(node, ast.Return) and node.value is not None and not (
                isinstance(node.value, ast.Constant) and node.value.value is None):
            c.append((node, "return"))
    return c


def apply(node, kind):
    if kind == "compare":
        node.ops[0] = CMP[type(node.ops[0])]()
    elif kind == "boolop":
        node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    elif kind == "not":
        node.op = ast.UAdd()
    elif kind == "const":
        v = node.value
        node.value = (not v) if isinstance(v, bool) else (v + 1 if isinstance(v, int) else v + "_x")
    elif kind in ("return", "drop_call"):
        node.value = ast.Constant(value=None)


def mutation_score(workdir, patch, f2p, max_mutants=12):
    wt = Path(workdir)
    results = []
    for rel, lines in added_lines(patch).items():
        src = (wt / rel).read_text()
        n = len(candidates(ast.parse(src), lines))
        step = max(1, n // max_mutants) if n else 1
        for i in range(0, n, step):
            if len(results) >= max_mutants:
                break
            tree = ast.parse(src)
            node, kind = candidates(tree, lines)[i]
            apply(node, kind)
            line = node.lineno
            (wt / rel).write_text(ast.unparse(ast.fix_missing_locations(tree)) + "\n", newline="\n")
            try:
                p, res = localcheck.pytest(wt, ["-x", *sorted({t.split("::")[0] for t in f2p})], timeout=180)
                killed = p.returncode != 0
            except Exception:
                killed = True  # a timeout or crash counts as detected
            results.append({"file": rel, "line": line, "operator": kind, "killed": killed})
        (wt / rel).write_text(src, newline="\n")
    total = len(results)
    k = sum(r["killed"] for r in results)
    return {"mutants": total, "killed": k, "kill_rate": round(k / total, 3) if total else None, "detail": results}
