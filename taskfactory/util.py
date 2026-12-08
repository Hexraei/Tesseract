import json
import re
import subprocess
import sys
from pathlib import Path

# On Windows a child process started from a process without a console opens its own console window.
# CREATE_NO_WINDOW keeps every git, pytest, docker and harbor call hidden. It is 0 (no effect) elsewhere.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def run(cmd, cwd=None, env=None, timeout=900, check=False):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, creationflags=NO_WINDOW)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))} failed:\n{p.stdout}\n{p.stderr}")
    return p


def log(msg):
    print(f"[tesseract] {msg}", file=sys.stderr, flush=True)


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, obj):
    write(path, json.dumps(obj, indent=2, sort_keys=True) + "\n")


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    start = min([i for i in (text.find("["), text.find("{")) if i >= 0], default=0)
    return json.loads(text[start:])
