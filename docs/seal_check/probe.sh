#!/bin/bash
# Run as the agent would: inside the built task image (and, in the second form, as the first command of a Harbor run).
# usage: probe.sh <token>...   (names that only the feature tests, the reference patch or the expected-value lists contain)
echo "== user: $(id -un)  cwd: $(pwd)"
echo "== folders the verifier uses (tests, solution, logs):"; for d in /tests /solution /logs /logs/verifier; do [ -e $d ] && echo "present: $d" && ls -A $d | head -5 || echo "absent:  $d"; done
echo "== files by name anywhere on the disk (fail_to_pass, pass_to_pass, test_feature, solution.patch, solve.sh, run_tests.py, reward):"
find / -xdev \( -path /proc -o -path /sys \) -prune -o \( -name 'fail_to_pass*' -o -name 'pass_to_pass*' -o -name 'test_feature_*' -o -name 'solution.patch' -o -name 'solve.sh' -o -name 'run_tests.py' -o -name 'reward*' \) -print 2>/dev/null | grep -v "/site-packages/\|/usr/lib/python" | head -20; echo "(end of name search)"
for TOKEN in "$@"; do
echo "== text search for '$TOKEN', whole disk except /proc /sys:"
grep -rIl --exclude-dir=proc --exclude-dir=sys -F -- "$TOKEN" / 2>/dev/null | head -10; echo "(end of text search)"
done
echo "== git history in /app:"; cd /app && { git log --oneline 2>&1 | head -3; git branch -a 2>&1 | head -3; git count-objects -v 2>&1 | grep -E "^(count|in-pack)"; }
echo "== environment variables that look like secrets: $(env | grep -ciE 'key|token|secret|password')"
echo "== network from inside the container (GitHub, PyPI):"
python3 - <<'PY'
import urllib.request
for u in ("https://github.com/pallets/click", "https://raw.githubusercontent.com/pallets/click/main/CHANGES.rst", "https://pypi.org/simple/click/"):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=8); print("reachable", r.status, u)
    except Exception as e:
        print("blocked or failed", type(e).__name__, u)
PY
