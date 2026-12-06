"""Search/replace edit blocks. The model edits files; git produces the real patch."""
import difflib, re
from pathlib import Path

BLOCK = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.S)

# Anchor edit: ONE exact existing line plus new code inserted before or after it. A single line is easy to copy exactly.
ANCHOR = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< ANCHOR (AFTER|BEFORE)\n([^\n]+)\n=======\n(.*?)\n>>>>>>> INSERT", re.S)


def anchor_edits(text):
    """Turn ANCHOR blocks into ordinary (path, search, replace) edits; apply_edits then checks the line matches exactly once."""
    out = []
    for path, where, line, code in ANCHOR.findall(text):
        out.append((path, line, line + "\n" + code if where == "AFTER" else code + "\n" + line))
    return out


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
    first = next((l.strip() for l in search.splitlines() if l.strip()), "")
    near = difflib.get_close_matches(first, [l.strip() for l in lines], n=n, cutoff=0.5)
    out = []
    for hit in near:
        i = next(k for k, l in enumerate(lines) if l.strip() == hit)
        out.append(f"--- exact text of {path_hint(i)} ---\n" + "\n".join(lines[i:i + ctx]))
    return ("\nThe first SEARCH line was not found as written. Closest real lines in the file, copy them exactly:\n"
            + "\n".join(out)) if out else "\nNo similar line exists in this file; check the file name and copy text from the source shown."


def path_hint(i):
    return f"line {i + 1}"


def apply_edits(root, edits):
    for path, search, replace in edits:
        if not path.startswith("src/click/"):
            raise ValueError(f"edit outside src/click/: {path}")
        f = Path(root) / path
        src = f.read_text()
        if src.count(search) != 1:
            raise ValueError(f"SEARCH block must match exactly once in {path} (matched {src.count(search)})"
                             + (_closest(src, search) if src.count(search) == 0 else ""))
        f.write_text(src.replace(search, replace))
