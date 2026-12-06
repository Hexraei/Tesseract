"""Quality checks that are not in the organisers' list: instruction leak, variation score."""
import itertools, re
from .mutate import added_lines


def leak_check(instruction, patch):
    """Fails if instruction.md contains a diff block or copies substantial added code lines verbatim."""
    problems = []
    if re.search(r"^```(diff|patch)", instruction, re.M) or "diff --git" in instruction:
        problems.append("contains a diff")
    added = [l[1:].strip() for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++")]
    copied = [l for l in added if len(l) >= 30 and not l.startswith(("#", '"""')) and l in instruction]
    if copied:
        problems.append(f"copies {len(copied)} added code line(s) verbatim")
    return {"ok": not problems, "problems": problems}


def _features(t):
    toks = lambda s: set(re.findall(r"[a-z]{3,}", s.lower()))
    return {"files": set(t["files"]), "category": {t["category"]}, "symbols": set(t["symbols"]),
            "tests": toks(" ".join(n.split("::")[-1] for n in t["tests"]))}


def jaccard_distance(a, b):
    u = a | b
    return 0.0 if not u else 1 - len(a & b) / len(u)


def variation(tasks):
    """tasks: list of {id, category, files, symbols, tests}. Pair distance is the mean Jaccard distance over
    touched files, category, new identifiers and test-name words. Returns the matrix and the minimum."""
    pairs = {}
    for a, b in itertools.combinations(tasks, 2):
        fa, fb = _features(a), _features(b)
        d = sum(jaccard_distance(fa[k], fb[k]) for k in fa) / len(fa)
        pairs[f"{a['id']} vs {b['id']}"] = round(d, 3)
    vals = list(pairs.values())
    return {"pairs": pairs, "min": min(vals) if vals else None, "mean": round(sum(vals) / len(vals), 3) if vals else None,
            "distinct_categories": len({t["category"] for t in tasks})}
