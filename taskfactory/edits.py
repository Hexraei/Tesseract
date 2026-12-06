"""Search/replace edit blocks. The model edits files; git produces the real patch."""
import re
from pathlib import Path

BLOCK = re.compile(r"=== EDIT: (\S+) ===\n<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.S)


def parse_response(text):
    def section(name):
        m = re.search(rf"=== {name} ===\n(.*?)(?=\n=== (?:INSTRUCTION|EDIT|TEST FILE|END)|\Z)", text, re.S)
        return m.group(1).strip("\n") if m else ""
    tf = re.search(r"=== TEST FILE ===\n(.*?)\n=== END ===", text, re.S)
    return {"instruction": section("INSTRUCTION").strip() + "\n",
            "edits": BLOCK.findall(text),
            "test_file": (tf.group(1).strip("\n") + "\n") if tf else ""}


def apply_edits(root, edits):
    for path, search, replace in edits:
        if not path.startswith("src/click/"):
            raise ValueError(f"edit outside src/click/: {path}")
        f = Path(root) / path
        src = f.read_text()
        if src.count(search) != 1:
            raise ValueError(f"SEARCH block must match exactly once in {path} (matched {src.count(search)})")
        f.write_text(src.replace(search, replace))
