"""Search/replace edit blocks. The model edits files; git produces the real patch."""
import ast
import difflib
import re
import textwrap
from pathlib import Path

from . import config

BLOCK = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.S)

# Anchor edit: ONE exact existing line plus new code inserted before or after it. A single line is easy to copy exactly.
ANCHOR = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< ANCHOR (AFTER|BEFORE)\n([^\n]+)\n=======\n(.*?)\n>>>>>>> (?:INSERT|REPLACE)", re.S)


# Function-replace edit: the full new text of ONE existing function or method, applied by name through the AST.
FUNC = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< FUNCTION (\S+)\n(.*?)\n>>>>>>> (?:END|REPLACE|INSERT)", re.S)


def _replace_function(src, name, code):
    """name is `func` (top level) or `Class.method`. Replaces decorators + body of that one definition; error unless it exists once."""
    try:
        tree, parts = ast.parse(src), name.split(".")
    except SyntaxError as e:     # an earlier edit in the same answer broke the file: report it to the repair loop, never crash
        raise ValueError(f"the file no longer parses before FUNCTION {name} (an earlier edit broke it: {e.msg}, line {e.lineno})") from e
    scope, node = tree.body, None
    for part in parts:
        hits = [n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == part]
        if len(hits) > 1:      # typing overloads are stubs; the one real implementation is the target
            hits = [n for n in hits if not any("overload" in ast.unparse(d) for d in getattr(n, "decorator_list", []))]
        if len(hits) != 1:
            raise ValueError(f"FUNCTION {name} must match exactly once (matched {len(hits)}); give `func` or `Class.method`")
        node = hits[0]
        scope = node.body
    first = min([node.lineno] + [d.lineno for d in node.decorator_list])
    lines = src.split("\n")
    pad = " " * node.col_offset
    new = [pad + ln if ln.strip() else ln for ln in textwrap.dedent(code.rstrip("\n")).split("\n")]
    lines[first - 1:node.end_lineno] = new
    return "\n".join(lines)


def anchor_edits(text):
    """ANCHOR blocks become (path, anchor_line, code, where) edits; apply_edits checks the line matches exactly once."""
    return ([(path, line, code, where) for path, where, line, code in ANCHOR.findall(text)]
            + [(path, name, code, "FUNCTION") for path, name, code in FUNC.findall(text)])


def _anchor(src, line, code, where):
    """Insert code before or after the anchor line. BEFORE goes above any decorators sitting directly on the anchor."""
    lines = src.split("\n")
    i = lines.index(line)
    if where == "BEFORE":
        indent = line[:len(line) - len(line.lstrip())]
        while i > 0 and lines[i - 1].startswith(indent + "@"):
            i -= 1
        lines[i:i] = code.split("\n")
    else:
        # AFTER a def/class header means after the whole definition, never inside its signature or body
        end = _definition_end(src, i + 1) if re.match(r"\s*(async\s+def|def|class)\s", line) else None
        if end is None:
            lines[i + 1:i + 1] = code.split("\n")
        else:
            lines[end:end] = ["", *code.split("\n")]
    return "\n".join(lines)


def _definition_end(src, lineno):
    """Last line number of the function or class that starts on lineno, or None if the source does not parse."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.lineno == lineno:
            return node.end_lineno
    return None


def parse_response(text):
    def section(name):
        m = re.search(rf"=== {name} ===\n(.*?)(?=\n=== (?:INSTRUCTION|EDIT|TEST FILE|END)|\Z)", text, re.S)
        return m.group(1).strip("\n") if m else ""
    tf = re.search(r"=== TEST FILE ===\n(.*?)\n=== END ===", text, re.S)
    return {"instruction": section("INSTRUCTION").strip() + "\n",
            "edits": BLOCK.findall(text) + anchor_edits(text),
            "test_file": (tf.group(1).strip("\n") + "\n") if tf else ""}


def _closest(src, search, n=2, ctx=4):
    """Repair hint for the model: the real lines in the file that look most like the first SEARCH line."""
    lines = src.splitlines()
    first = next((ln.strip() for ln in search.splitlines() if ln.strip()), "")
    near = difflib.get_close_matches(first, [ln.strip() for ln in lines], n=n, cutoff=0.5)
    out = []
    for hit in near:
        i = next(k for k, ln in enumerate(lines) if ln.strip() == hit)
        out.append(f"--- exact text of {path_hint(i)} ---\n" + "\n".join(lines[i:i + ctx]))
    return ("\nThe first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:\n"
            + "\n".join(out)) if out else "\nNo similar line exists in this file; check the file name and copy text from the source shown."


def path_hint(i):
    return f"line {i + 1}"


def apply_edits(root, edits):
    for edit in edits:
        path, search = edit[0], edit[1]
        if not path.startswith(config.SRC + "/"):
            raise ValueError(f"edit outside {config.SRC}/: {path}")
        f = Path(root) / path
        src = f.read_text()
        if len(edit) == 4 and edit[3] == "FUNCTION":
            f.write_text(_replace_function(src, search, edit[2]), newline="\n")
            continue
        if len(edit) == 4:      # anchor edit: the anchor is one whole line that must occur exactly once
            n = src.split("\n").count(search)
            if n != 1:
                raise ValueError(f"SEARCH block must match exactly once in {path} (matched {n})"
                                 + (_closest(src, search) if n == 0 else ""))
            f.write_text(_anchor(src, search, edit[2], edit[3]), newline="\n")
            continue
        replace = edit[2]
        if src.count(search) != 1:
            raise ValueError(f"SEARCH block must match exactly once in {path} (matched {src.count(search)})"
                             + (_closest(src, search) if src.count(search) == 0 else ""))
        f.write_text(src.replace(search, replace), newline="\n")
