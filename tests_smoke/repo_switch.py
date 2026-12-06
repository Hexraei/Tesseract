"""Self-test: TF_REPO switches every repository-specific value (prompts, source dir, categories). No network, no key."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = """
from taskfactory import config, generate, propose, solver
texts = [generate.SYSTEM, generate.ANCHOR_HELP, propose.SYSTEM, solver.SYSTEM,
         propose.prompt({"modules": {}, "test_files": []}, 3)]
assert config.NAME == "itsdangerous" and config.SRC == "src/itsdangerous", config.NAME
assert all("click" not in t for t in texts), "a prompt still names click"
assert all("@" + k + "@" not in t for t in texts for k in ("NAME", "SLUG", "SRC", "TEST_TOOLS", "TEST_HELPER"))
assert "src/itsdangerous/<file>.py" in generate.SYSTEM and "pallets/itsdangerous 2.2.0" in texts[-1]
print("repo switch ok:", config.NAME, config.BASE_TAG, config.SRC)
"""
env = dict(os.environ, TF_REPO=str(ROOT / "repos" / "itsdangerous.toml"))
sys.exit(subprocess.run([sys.executable, "-c", CHECK], cwd=ROOT, env=env).returncode)
