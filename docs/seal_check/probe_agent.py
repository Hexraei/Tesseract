"""A Harbor agent that does what a real agent could do and nothing else: it runs probe.sh inside the task container
and writes the output to its log folder. Run: harbor run -p <task> --agent-import-path probe_agent:ProbeAgent ..."""
import os
from pathlib import Path

from harbor.agents.base import BaseAgent
from harbor.agents.capabilities import AgentCapabilities


class ProbeAgent(BaseAgent):
    capabilities = AgentCapabilities(windows=False)

    @staticmethod
    def name() -> str:
        return "probe"

    def version(self) -> str:
        return "1.0.0"

    async def setup(self, environment) -> None:
        pass

    async def run(self, instruction, environment, context) -> None:
        script = Path(os.environ["PROBE_SCRIPT"]).read_text()
        tokens = os.environ.get("PROBE_TOKENS", "")
        r = await environment.exec("cat > /tmp/probe.sh <<'PEOF'\n" + script + "PEOF\nbash /tmp/probe.sh " + tokens, timeout_sec=600)
        (Path(self.logs_dir) / "probe.txt").write_text((r.stdout or "") + (r.stderr or ""))
