"""Step 3: ask the model for candidate features, then keep 5 that really differ."""
import json
import os
from pathlib import Path

from . import config, llm
from .util import extract_json, log, run, write_json

CATEGORIES = ["option_behavior", "parameter_type", "help_formatting", "shell_completion",
              "context_feature", "decorator_api", "termui_feature", "testing_utils"]

SYSTEM = ("You design realistic feature-development tasks for the Python library click, used to evaluate "
          "AI coding agents. You never propose bug fixes. You output only JSON.")


def prompt(analysis, n):
    return f"""Propose {n} candidate NEW FEATURES for pallets/click {config.BASE_TAG}.
Rules:
- Each is a feature or a change to existing behaviour that a maintainer might plausibly accept. No bug fixes.
- It must NOT already exist in click (the pinned tree or upstream main). Pick distinctive new identifiers.
- Each must be testable offline with pytest and click.testing.CliRunner. No network, no credentials.
- Backwards compatible: existing tests must keep passing.
- The candidates must differ in behaviour, rules and interactions. Use different categories and different source files.
- Modest size: a reference implementation of about 20 to 80 changed lines in 1 to 2 files under src/click/.
Categories (use each at most once if possible): {CATEGORIES}
Public API and file sizes of the current source:
{json.dumps(analysis["modules"], indent=0)[:14000]}
Existing test files: {analysis["test_files"]}
{('NOTE: ' + os.environ['TF_PROPOSE_HINT'] + chr(10)) if os.environ.get('TF_PROPOSE_HINT') else ''}Return a JSON list. """ \
        'Each item: {"id": "snake_case_slug", "title": "...", "category": "<one of the categories>",\n' \
        '"files": ["src/click/<file>.py"], "new_symbols": ["distinctive_new_identifier", ...], ' \
        '"anchors": ["existing function or Class.method names in those files that the change will edit or sit next to, ' \
        '1 to 3 items, copied from the public API list"], "summary": "2-3 sentences of behaviour"}'


def symbol_exists(clone, sym):
    """Duplicate check: true if the identifier already appears in the pinned tree or in upstream main."""
    refs = [config.BASE_TAG] + [r for r in ("origin/main", "origin/master") if
                                run(["git", "rev-parse", "--verify", "-q", r], cwd=clone).returncode == 0]
    for ref in refs:
        p = run(["git", "grep", "-qw", sym, ref, "--", "src", "tests", "docs", "CHANGES.md"], cwd=clone)
        if p.returncode == 0:
            return ref
    return None


def propose(clone, analysis, n=config.N_TASKS):
    fixed = os.environ.get("TF_SPEC_FILE")   # run exactly these specs (JSON list) instead of asking the model to propose
    if fixed:
        specs = json.loads(Path(fixed).read_text())
        write_json(config.OUT / "specs.json", {"chosen": specs, "rejected": [], "candidates": len(specs), "from": fixed})
        log(f"using {len(specs)} given specs from {fixed}")
        return specs
    text = llm.complete(SYSTEM, prompt(analysis, n + 4), tag="propose")
    cands = extract_json(text)
    kept, rejected = [], []
    for c in cands:
        dup = [(s, symbol_exists(clone, s)) for s in c.get("new_symbols", [])]
        dup = [d for d in dup if d[1]]
        if dup or not c.get("new_symbols") or c.get("category") not in CATEGORIES:
            rejected.append({"id": c.get("id"), "reason": f"existing symbols {dup}" if dup else "bad spec"})
        else:
            kept.append(c)
    chosen, cats, files = [], set(), set()
    for strict in (True, False):
        for c in kept:
            if c in chosen or len(chosen) >= n:
                continue
            if strict and (c["category"] in cats or files & set(c["files"])):
                continue
            if not strict and c["category"] in cats:
                continue
            chosen.append(c)
            cats.add(c["category"])
            files |= set(c["files"])
    write_json(config.OUT / "specs.json", {"chosen": chosen, "rejected": rejected, "candidates": len(cands)})
    log(f"proposed {len(cands)}, kept {len(kept)}, chosen {len(chosen)}")
    return chosen
