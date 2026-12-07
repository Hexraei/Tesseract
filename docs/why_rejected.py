"""Counts why generation attempts were rejected, from the per-attempt files a run writes to <out>/attempts/<task>/attempt_N.txt.
Usage: python3 docs/why_rejected.py runs/out_q3 [more run folders]"""
import collections
import re
import sys
from pathlib import Path

count, first = collections.Counter(), {}
for run in sys.argv[1:]:
    for f in sorted(Path(run).glob("attempts/*/attempt_*.txt")):
        head = f.read_text().split("\n", 3)
        kind = "accepted" if head[0].endswith("accepted") else re.sub(r"[:(\[].*", "", head[2])[:60] or "unknown"
        count[kind] += 1
        first.setdefault(kind, f)
for kind, n in count.most_common():
    print(f"{n:4}  {kind}   e.g. {first[kind]}")
