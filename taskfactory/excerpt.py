"""Shrink a big source file for the model: imports, an outline of every definition, and the full text of only
the definitions the feature touches (the spec's anchors). Keeps each generate call small."""
import ast
import re

MAX_CLASS_LINES = 220


def _start(node):
    return min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])


def _find(tree, name):
    """Return (class_node_or_None, node) for 'func', 'Class' or 'Class.method'."""
    cls, _, meth = name.partition(".")
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == cls:
            if not meth:
                return None, n
            if isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name == meth:
                        return n, m
    return None, None


def _guess(tree, words, k=3):
    scored = []
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    scored.append((sum(w in m.name.lower() for w in words), f"{n.name}.{m.name}"))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scored.append((sum(w in n.name.lower() for w in words), n.name))
    scored.sort(key=lambda t: -t[0])
    return [n for s, n in scored[:k] if s > 0]


def excerpt(text, anchors, hint="", max_chars=36000):
    lines = text.splitlines()
    tree = ast.parse(text)
    first = min((_start(n) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))), default=len(lines))
    out = [f"----- file header (lines 1-{min(first - 1, 120)}) -----", *lines[:min(first - 1, 120)]]
    out.append("----- outline of all top-level definitions (line: signature) -----")
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append(f"{n.lineno}: {lines[n.lineno - 1].strip()}")
            if isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        out.append(f"    {m.lineno}: {lines[m.lineno - 1].strip()}")
    valid = [a for a in anchors if _find(tree, a)[1] is not None]
    if not valid:
        valid = _guess(tree, [w for w in re.findall(r"[a-z]{4,}", hint.lower())])
    budget = max_chars - sum(len(ln) + 1 for ln in out)
    shown = []
    for a in valid:
        cls, node = _find(tree, a)
        s, e = _start(node), node.end_lineno
        if isinstance(node, ast.ClassDef) and e - s > MAX_CLASS_LINES:
            continue   # too big, only its outline is shown; the spec should name a method
        block = []
        if cls is not None:
            block += [lines[cls.lineno - 1], "    ..."]
        block += lines[s - 1:e]
        body = "\n".join(block)
        if len(body) > budget:
            continue
        budget -= len(body)
        shown.append(f"----- full source of {a} (lines {s}-{e}) -----\n{body}")
    return "\n".join(out) + "\n" + "\n".join(shown) + "\n", valid
