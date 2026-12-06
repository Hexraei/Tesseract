"""Step 4: write instruction, reference change and tests for one spec. Failed candidates go back to the
model with the error text (up to MAX_REPAIRS times). Nothing is edited by hand."""
import os
from pathlib import Path
from . import config, llm, localcheck
from .edits import parse_response
from .excerpt import excerpt
from .util import log

SYSTEM = """You write one feature-development task for evaluating AI coding agents on the Python library click.
You output exactly this structure and nothing else.

=== INSTRUCTION ===
<instruction.md text: the complete requirement for the agent. State the behaviour, the exact public names and
signatures the tests use, edge cases and error messages the tests check. Plain prose and small usage examples.
Do NOT paste the implementation, do NOT mention tests files or the patch.>
=== EDIT: src/click/<file>.py ===
<<<<<<< SEARCH
<exact existing lines, must match the file exactly once>
=======
<replacement lines>
>>>>>>> REPLACE
(more EDIT blocks as needed, only under src/click/)
=== TEST FILE ===
<complete pytest module. 4 to 8 tests. Uses only pytest, click and click.testing.CliRunner. No network.
Every test must FAIL on the unmodified code and PASS with your edits. Use only behaviour the instruction states.
Tests must be deterministic.>
=== END ===
Rules: a feature or behaviour change, not a bug fix. Backwards compatible. Keep it to about 20-80 changed lines."""


ANCHOR_HELP = """
ANCHOR edits (preferred, because copying one line exactly is easy): instead of a SEARCH/REPLACE block you may use
=== EDIT: src/click/<file>.py ===
<<<<<<< ANCHOR AFTER
<ONE exact existing line of the file, including its indentation, that occurs only once>
=======
<new lines to insert directly after that line>
>>>>>>> INSERT
Use ANCHOR BEFORE to insert the new lines directly before the anchor line. To add a new top-level function or class,
anchor BEFORE an existing unique top-level `def` or `class` line. To add a method, anchor BEFORE a unique `def` line
of a neighbouring method (same indentation). Use SEARCH/REPLACE only when you must change existing lines.
FUNCTION edits (best when you change an existing function or method): give its full new text, replaced by name.
=== EDIT: src/click/<file>.py ===
<<<<<<< FUNCTION name_or_Class.method
<the COMPLETE new definition, decorators included, indentation as in the file>
>>>>>>> END
Use `func` for a top-level function and `Class.method` for a method. The name must exist exactly once. Write the whole function, not a diff.
"""


def build_prompt(clone, spec, feedback=None):
    files = ""
    for f in spec["files"][:2]:
        src = (Path(clone) / f).read_text()
        ex, used = excerpt(src, spec.get("anchors", []), hint=spec["title"] + " " + spec["summary"])
        files += (f"\n===== {f}: excerpt (imports, outline of all definitions, full text of the parts to change: {used}) "
                  f"=====\nEdit blocks must copy SEARCH text exactly from the full-source parts below.\n{ex}\n")
    p = (ANCHOR_HELP if os.environ.get("TF_ANCHOR") else "")
    p += (f"Feature spec:\nid: {spec['id']}\ntitle: {spec['title']}\ncategory: {spec['category']}\n"
         f"summary: {spec['summary']}\nnew identifiers to introduce: {spec['new_symbols']}\n\n"
         f"Source excerpts (click {config.BASE_TAG}):\n{files}")
    if feedback:
        p += f"\n\nYour previous attempt was rejected by the automatic validator:\n{feedback}\nWrite the full answer again, fixed."
    return p


def generate(clone, spec, p2p):
    feedback = None
    attempts = []
    for attempt in range(config.MAX_REPAIRS + 1):
        try:
            text = llm.complete(SYSTEM, build_prompt(clone, spec, feedback), tag=f"generate:{spec['id']}:{attempt}")
        except llm.LLMUnavailable as e:
            attempts.append({"attempt": attempt, "result": f"no model response: {e}"})
            break
        gen = parse_response(text)
        ok, info = localcheck.check(clone, spec["id"], gen, p2p) if gen["edits"] and gen["test_file"] else (
            False, {"error": "response missing edits or test file"})
        attempts.append({"attempt": attempt, "result": "accepted" if ok else info["error"][:400]})
        log(f"{spec['id']} attempt {attempt}: {'accepted' if ok else 'rejected'}")
        if ok:
            return {"spec": spec, "gen": gen, "check": info, "attempts": attempts}
        feedback = info["error"]
    return {"spec": spec, "gen": None, "check": None, "attempts": attempts}
