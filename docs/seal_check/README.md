# Seal check: what a solving agent can reach inside the task container

`probe.sh` looks for the tests, the expected-value lists, the reference patch and the solution from inside the container. It checks:
the verifier's folders (`/tests`, `/solution`), files with the telling names anywhere on the disk, a text search of the whole disk for two
names that only the feature tests or the patch contain (the first failing test's name and a new identifier), the git history of `/app`,
secret-looking environment variables, and the network.

Two ways it was run:

1. **All 9 tasks, in the built image** (`<task>.txt`): `docker build` of each task's `environment/`, then `docker run` with nothing mounted
   except the probe script.
2. **One task, in a real Harbor run with a non-oracle agent** (`harbor_agent_style_hyperlink.txt`): `probe_agent.py` is a Harbor agent that
   runs the probe through the same environment interface a solving agent uses. Run from `docs/seal_check` with
   `PROBE_SCRIPT=probe.sh PROBE_TOKENS="<tokens>" PYTHONPATH=. harbor run -p <task> --agent-import-path probe_agent:ProbeAgent ...`.
   `harbor_run_style_hyperlink.txt` is the same probe as the first command of an oracle run, for contrast: the oracle agent is given
   `/solution` by design, a solving agent is not.

## What was found

- `/tests` and `/solution` do not exist while the agent works (9 of 9 images; the live agent run too). The verifier mounts the tests only when it runs.
- No file named `fail_to_pass*`, `pass_to_pass*`, `test_feature_*`, `solution.patch`, `solve.sh`, `run_tests.py` or `reward*` exists outside Python's own packages (9 of 9).
- The test name and the new identifier appear nowhere on the disk. Where a probe name is an ordinary word (`hidden`, `aliases`, `write_section`),
  the only hits are unrelated system files (C headers, `/etc`, the standard library's `configparser`), never anything under `/app`.
- `/app` has one commit (`base`); the upstream history was dropped.
- The one secret-looking variable is `GPG_KEY`, the Python base image's public signing key id, not a secret.
- **The network is open.** GitHub and PyPI answered. Upstream `raw.githubusercontent.com` returned an error for the one file tried. An
  agent could fetch upstream click, so the duplicate check (every new identifier searched in the pinned tree and in upstream `main`) is
  what keeps the answer from being copied from upstream. A newer click on PyPI was not searched in this check.
- The probe ran as root, as an agent would. A root solution can change anything inside its own container; this is the limit already
  written in `DESIGN.md`.
