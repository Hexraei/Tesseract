"""Step 4: write instruction, reference change and tests for one spec. Failed candidates go back to the
model with the error text (up to MAX_REPAIRS times). Nothing is edited by hand."""
import os
from pathlib import Path

from . import checks, config, llm, localcheck, mutate
from .edits import parse_response
from .excerpt import excerpt
from .util import log

SYSTEM = config.fill("""You write one feature-development task for evaluating AI coding agents on the Python library @NAME@.
You output exactly this structure and nothing else.

=== INSTRUCTION ===
<instruction.md text: the complete requirement for the agent. State the behaviour, the exact public names and
signatures the tests use, edge cases and error messages the tests check. Plain prose and small usage examples.
Do NOT paste the implementation, do NOT mention tests files or the patch.>
=== EDIT: @SRC@/<file>.py ===
<<<<<<< SEARCH
<exact existing lines, must match the file exactly once>
=======
<replacement lines>
>>>>>>> REPLACE
(more EDIT blocks as needed, only under @SRC@/)
=== TEST FILE ===
<complete pytest module. 4 to 8 tests. Uses only pytest, @TEST_TOOLS@. No network.
Every test must FAIL on the unmodified code and PASS with your edits. Use only behaviour the instruction states.
Tests must be deterministic.>
=== END ===
Edit format rules: ONE search/replace pair per EDIT block (never repeat the <<<<<<< SEARCH or ======= markers inside one block).
Prefer FUNCTION edits (see below) over SEARCH/REPLACE: the model must never retype a signature or body from memory. A SEARCH block
may only contain lines copied character for character from the source shown below, at most 6 lines; never put "..." in it.
Edit only files whose source is shown below. If the feature needs another file, keep the feature inside the shown files.
Test rules: import @NAME@ names inside each test function, never at module level, so the module always collects. Every test must
call the NEW behaviour and assert something that is false before your edits; do not assert behaviour that already exists.
A new method or attribute must not reuse a name that already exists on the same class or module: """ \
    """check the source shown, and pick a distinctive name.
Rules: a feature or behaviour change, not a bug fix. Backwards compatible. Keep it to about 20-80 changed lines.""")


ANCHOR_HELP = config.fill("""
ANCHOR edits (preferred, because copying one line exactly is easy): instead of a SEARCH/REPLACE block you may use
=== EDIT: @SRC@/<file>.py ===
<<<<<<< ANCHOR AFTER
<ONE exact existing line of the file, including its indentation, that occurs only once>
=======
<new lines to insert directly after that line>
>>>>>>> INSERT
Use ANCHOR BEFORE to insert the new lines directly before the anchor line. To add a new top-level function or class,
anchor BEFORE an existing unique top-level `def` or `class` line. To add a method, anchor BEFORE a unique `def` line
of a neighbouring method (same indentation). Use SEARCH/REPLACE only when you must change existing lines.
FUNCTION edits (best when you change an existing function or method): give its full new text, replaced by name.
=== EDIT: @SRC@/<file>.py ===
<<<<<<< FUNCTION name_or_Class.method
<the COMPLETE new definition, decorators included, indentation as in the file>
>>>>>>> END
Use `func` for a top-level function and `Class.method` for a method. The name must exist exactly once. Write the whole function, not a diff.
""")


def build_prompt(clone, spec, feedback=None, previous=None):
    files = ""
    for f in spec["files"][:2]:
        src = (Path(clone) / f).read_text()
        ex, used = excerpt(src, spec.get("anchors", []), hint=spec["title"] + " " + spec["summary"])
        files += (f"\n===== {f}: excerpt (imports, outline of all definitions, full text of the parts to change: {used}) "
                  f"=====\nEdit blocks must copy SEARCH text exactly from the full-source parts below.\n{ex}\n")
    p = ANCHOR_HELP
    p += (f"Feature spec:\nid: {spec['id']}\ntitle: {spec['title']}\ncategory: {spec['category']}\n"
         f"summary: {spec['summary']}\nnew identifiers to introduce: {spec['new_symbols']}\n\n"
         f"Source excerpts ({config.NAME} {config.BASE_TAG}):\n{files}")
    if feedback and previous:   # TF_REPAIR_V2: show the rejected answer so the model fixes it instead of starting over
        p += (f"\n\nYour previous answer was:\n{previous[:14000]}\n\nIt was rejected by the automatic validator:\n{feedback}\n"
              "Write the full answer again in the same format. Keep the parts that worked and change only what the error points at.")
    elif feedback:
        p += f"\n\nYour previous attempt was rejected by the automatic validator:\n{feedback}\nWrite the full answer again, fixed."
    return p


def _repair_context(clone, spec, gen, err):
    """Extra repair text: when a SEARCH block failed, show the real full source of the file(s) the answer edited if the model never saw
    them, and tell it to use a FUNCTION edit. No effect on other errors."""
    if "SEARCH block must match" not in err:
        return ""
    out = "\nRepair rule: do NOT use SEARCH/REPLACE for this edit. Use FUNCTION or ANCHOR edits, which need no multi-line exact copy."
    shown = set(spec["files"][:2])
    for e in gen["edits"]:
        f = e[0]
        if f in shown or not f.startswith(config.SRC + "/") or not (Path(clone) / f).exists():
            continue
        shown.add(f)
        ex, _ = excerpt((Path(clone) / f).read_text(), spec.get("anchors", []), hint=spec["title"] + " " + spec["summary"])
        out += f"\n===== {f}: excerpt of a file you edited but had not been shown =====\n{ex}"
    return out


def missing_parts(text, gen):
    """Why an answer had nothing to check. With TF_REPAIR_V2 an ANCHOR block that did not parse says so, with the rule it broke."""
    if os.environ.get("TF_REPAIR_V2") and not gen["edits"] and "<<<<<<< ANCHOR" in text:
        return ("an ANCHOR block was not understood: the line right after `<<<<<<< ANCHOR AFTER` (or BEFORE) must be exactly ONE "
                "existing line of the file, with nothing else (no decorator line above it), then a line `=======`, the new code, "
                "and a closing line `>>>>>>> INSERT`. Use a single `def` line as the anchor.")
    return "response missing edits or test file"


def generate(clone, spec, p2p):
    feedback = previous = None
    attempts = []
    recorded = Path(os.environ["TF_ANSWERS_DIR"]) / f"{spec['id']}.txt" if os.environ.get("TF_ANSWERS_DIR") else None
    for attempt in range(config.MAX_REPAIRS + 1):
        if recorded and attempt:      # replay mode: one recorded answer, same checks, nobody to repair it
            break
        try:
            text = (recorded.read_text() if recorded else
                    llm.complete(SYSTEM, build_prompt(clone, spec, feedback, previous), tag=f"generate:{spec['id']}:{attempt}"))
        except llm.LLMUnavailable as e:
            attempts.append({"attempt": attempt, "result": f"no model response: {e}"})
            break
        except RuntimeError as e:   # e.g. an empty answer because reasoning used the whole token budget: one failed attempt
            attempts.append({"attempt": attempt, "result": f"unusable model response: {e}"[:400]})
            log(f"{spec['id']} attempt {attempt}: rejected (unusable model response)")
            feedback = ("Your previous answer was empty or cut off before the answer sections. "
                        "Think briefly and write the answer sections directly; keep the change small.")
            continue
        gen = parse_response(text)
        if os.environ.get("TF_REPAIR_V2"):
            previous = text
        ok, info = localcheck.check(clone, spec["id"], gen, p2p) if gen["edits"] and gen["test_file"] else (
            False, {"error": missing_parts(text, gen)})
        attempts.append({"attempt": attempt, "result": "accepted" if ok else info["error"][:400]})
        d = config.OUT / "attempts" / spec["id"]      # full detail of every attempt, for diagnosing why candidates fail
        d.mkdir(parents=True, exist_ok=True)
        (d / f"attempt_{attempt}.txt").write_text(f"RESULT: {'accepted' if ok else 'rejected'}\n\n{'' if ok else info['error']}\n\n"
                                                  f"=== MODEL ANSWER ===\n{text}\n")
        log(f"{spec['id']} attempt {attempt}: " + ("accepted" if ok else "rejected: " + info["error"].splitlines()[0][:150]))
        if ok and os.environ.get("TF_GATE_FEEDBACK") and attempt < config.MAX_REPAIRS:
            # Our own pass marks, checked early: a candidate that would fail the leak or mutation mark goes back to the model.
            leak = checks.leak_check(gen["instruction"], info["patch"])
            mut = mutate.mutation_score(info["workdir"], info["patch"], info["fail_to_pass"])
            problems = []
            if not leak["ok"]:
                problems.append("The instruction leaks the solution (" + "; ".join(leak["problems"]) + "). Describe behaviour in prose "
                                "and do not repeat code lines from your own patch in instruction.md.")
            if mut["kill_rate"] is not None and mut["kill_rate"] < config.MIN_MUTATION_KILL:
                alive = [f"{m['file']} line {m['line']} ({m['operator']})" for m in mut["detail"] if not m["killed"]][:8]
                problems.append(f"The tests are too weak: only {mut['killed']}/{mut['mutants']} small mutations of your patch "
                                "made a test fail "
                                f"(need at least {config.MIN_MUTATION_KILL:.0%}). Mutations nobody noticed: {', '.join(alive)}. "
                                "Add tests that pin down exact values, boundaries and error cases for those lines.")
            if problems:
                attempts.append({"attempt": attempt, "result": "gate feedback: " + " ".join(problems)[:400]})
                log(f"{spec['id']} attempt {attempt}: passed host checks, sent back for the leak or mutation mark")
                feedback = " ".join(problems)
                continue
        if ok:
            return {"spec": spec, "gen": gen, "check": info, "attempts": attempts}
        feedback = info["error"] + _repair_context(clone, spec, gen, info["error"])
    return {"spec": spec, "gen": None, "check": None, "attempts": attempts}
