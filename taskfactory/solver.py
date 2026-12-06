"""A model that plays the coding agent. It sees ONLY instruction.md plus a source excerpt of the module(s) to change.
It never sees the tests or the reference patch. Its edits are applied to a fresh copy of the repository at the base commit and
scored with the same reward rule as the Harbor verifier (any regression -> 0.0, else share of feature tests passing).

Simplification, stated openly: a real agent explores the repo with a shell. Here the solver is handed an excerpt of the
file(s) the reference patch touches (outline plus the anchor definitions), so this measures whether the INSTRUCTION is
enough to write a passing change, not how well a model searches a repo."""
import re
from pathlib import Path

from . import config, llm, localcheck
from .edits import apply_edits, parse_response
from .excerpt import excerpt
from .generate import ANCHOR_HELP
from .util import log, write

SYSTEM = config.fill("""You are a coding agent. You receive a feature request for the Python library @NAME@ and excerpts of its source.
Implement the feature. Output ONLY edit blocks, in exactly this form, and nothing else:

=== EDIT: @SRC@/<file>.py ===
<<<<<<< SEARCH
<exact existing lines, must match the file exactly once>
=======
<replacement lines>
>>>>>>> REPLACE

Only edit files under @SRC@/. Keep existing behaviour working. Hidden tests will check the behaviour described.""") + ANCHOR_HELP


def solver_prompt(clone, task, run_idx, n_runs):
    parts = [f"# Feature request\n\n{task['instruction']}\n", f"(Attempt {run_idx + 1} of {n_runs}.)\n"]
    for f in task["files"][:2]:
        src = (Path(clone) / f).read_text()
        ex, used = excerpt(src, task.get("anchors", []), hint=task["instruction"][:600])
        parts.append(f"\n===== {f} =====\nCopy SEARCH text exactly from the full-source parts.\n{ex}")
    return "\n".join(parts)


def reward_of(status, f2p, p2p):
    regress = [t for t in p2p if status.get(t) != "PASSED"]
    ok = [t for t in f2p if status.get(t) == "PASSED"]
    if regress:
        return 0.0, len(ok), regress[:5]
    return (1.0 if len(ok) == len(f2p) else len(ok) / len(f2p)), len(ok), []


def attempt(clone, task, p2p, model, run_idx=0, n_runs=1, label="solve"):
    """task: id, instruction, files, anchors, test_file (text), fail_to_pass. Returns a result dict, never raises on model trouble."""
    res = {"model": model or config.MODEL, "run": run_idx + 1, "reward": None, "note": ""}
    prompt = solver_prompt(clone, task, run_idx, n_runs)
    wt = None
    for round_ in range(2):     # one repair round: an edit that does not apply is a format slip, not a verdict on the task
        try:
            text = llm.complete(SYSTEM, prompt, tag=f"solve:{label}:{task['id']}:{run_idx}:{round_}", model=model)
        except llm.LLMUnavailable as e:
            res["note"] = f"not run: {e}"
            return res
        except RuntimeError as e:
            res["note"] = f"model error: {str(e)[:200]}"
            return res
        edits = parse_response(text)["edits"]
        dropped = len(set(re.findall(r"=== EDIT: (\S+) ===", text)) - {e[0] for e in edits})  # file blocks not parsed
        if not edits or dropped > 0:
            res.update(reward=0.0, note="no edit blocks in the answer" if not edits else "an edit block was not understood")
            if round_ == 0 and "<<<<<<<" in text:  # edit blocks were written but not understood: a format slip, repair once
                prompt += ("\n\nYour previous answer had no readable edit block. An ANCHOR block needs exactly ONE existing "
                           "source line right after `<<<<<<< ANCHOR AFTER` (or BEFORE), then `=======`, the new code and `>>>>>>> INSERT`; "
                           "use one `def` or `class` line as the anchor. A FUNCTION block needs a name, then the whole new definition, "
                           "then `>>>>>>> END`. Answer again.")
                continue
            return res
        wt = localcheck.fresh_tree(clone, f"{task['id']}-{label}-{run_idx}")
        test_rel = f"tests/test_feature_{task['id']}.py"
        write(wt / test_rel, task["test_file"])
        try:
            apply_edits(wt, edits)
            break
        except ValueError as e:
            res.update(reward=0.0, note=f"edits did not apply: {str(e)[:160]}")
            prompt += (f"\n\nYour previous answer did not apply: {str(e)[:1200]}\n"
                       "Answer again with edit blocks that apply (prefer ANCHOR or FUNCTION edits).")
    else:
        return res
    res["note"] = ""
    p, status = localcheck.pytest(wt, ["tests"])
    reward, n_ok, regress = reward_of(status, task["fail_to_pass"], p2p)
    if not status:  # nothing ran: the solver's edits left click unable to import
        return {**res, "reward": 0.0, "note": "tests did not run: click fails to import after the edits\n" + p.stdout[-300:]}
    if regress:     # a test that failed inside the full run but passes when run alone is intermittent, not a regression
        _, again = localcheck.pytest(wt, [t for t in p2p if status.get(t) != "PASSED"])
        status.update({t: v for t, v in again.items() if v == "PASSED"})
        reward, n_ok, regress = reward_of(status, task["fail_to_pass"], p2p)
    res.update(reward=round(reward, 3), feature_passed=n_ok, feature_total=len(task["fail_to_pass"]),
               note="regressions: " + ", ".join(regress) if regress else "")
    log(f"{label} {task['id']} run {run_idx + 1}: reward {res['reward']}")
    return res
