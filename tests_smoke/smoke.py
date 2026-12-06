"""Pipeline smoke test with a scripted model. Proves the machinery (edits -> patch -> checks -> package -> mutation
-> report) works. The scripted task here is only for that test, it is not a submission task."""
import json, os, sys
os.environ.update(TF_CLARITY="1", TF_WEAK_MODEL="weak", TF_STRONG_MODEL="strong", TF_DIFFICULTY_RUNS="1")
sys.path.insert(0, ".")
from taskfactory import llm, cli, config
import taskfactory.propose as P

SPEC = [{"id": "truncate_middle", "title": "Truncate text in the middle", "category": "termui_feature",
         "files": ["src/click/utils.py"], "new_symbols": ["truncate_middle_zq"], "anchors": ["make_str"], "summary": "x"}]
GEN = '''=== INSTRUCTION ===
Add `click.utils.truncate_middle_zq(text, width)` returning text unchanged when len(text) <= width, otherwise a string of exactly width characters with "..." in the middle. width below 5 raises ValueError.
=== EDIT: src/click/utils.py ===
<<<<<<< SEARCH
def make_str(value: t.Any) -> str:
=======
def truncate_middle_zq(text: str, width: int) -> str:
    if width < 5:
        raise ValueError("width must be at least 5")
    if len(text) <= width:
        return text
    keep = width - 3
    head = (keep + 1) // 2
    tail = keep // 2
    return text[:head] + "..." + (text[len(text) - tail:] if tail else "")


def make_str(value: t.Any) -> str:
>>>>>>> REPLACE
=== TEST FILE ===
import pytest
from click.utils import truncate_middle_zq as f

def test_short_unchanged():
    assert f("abc", 10) == "abc"

def test_exact_width():
    assert len(f("abcdefghijkl", 9)) == 9

def test_middle():
    assert f("abcdefghijkl", 9) == "abc...ijkl"[:0] + "abc...jkl"

def test_error():
    with pytest.raises(ValueError):
        f("abcdefgh", 4)
=== END ===
'''
GOOD = GEN.split("=== EDIT:", 1)[1].split("=== TEST FILE ===")[0]
GOOD = "=== EDIT:" + GOOD
BAD = GOOD.replace("raise ValueError", "pass  #")      # a weak solver that gets the error case wrong
def fake(system, prompt, tag="", model=None):
    if tag == "propose":
        return json.dumps(SPEC)
    if tag.startswith("solve:"):
        assert "=== TEST FILE" not in prompt and "pytest" not in prompt   # the solver must not see the tests
        return BAD if (model == "weak" or ":weak:" in tag) else GOOD
    return GEN
llm.complete = fake
config.OUT = config.ROOT / "out_smoke"; config.TASKS = config.OUT / "tasks"; config.LOGS = config.OUT / "logs"; config.REPORTS = config.OUT / "reports"
import taskfactory.repo, taskfactory.localcheck, taskfactory.package, taskfactory.report, taskfactory.generate, taskfactory.propose
cards, var, dropped = cli.build()
cli.finish(cards, var, dropped, docker=False)
