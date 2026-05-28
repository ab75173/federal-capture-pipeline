"""Stage 3 — choose the target the pre-ATO harness probes.

Offline uses the harness's deterministic demo targets to illustrate the brief. Live wraps
the *actual* LLM configuration behind the bid/no-bid agent, so the probes hit the real
system prompt and model the agent runs in production.
"""

from __future__ import annotations

from pre_ato_harness.targets import HardenedTarget, Target, VulnerableTarget
from procurement_agent_evals.models import CompanyProfile


def offline_target(insecure_demo: bool = False) -> Target:
    """A deterministic stand-in target for offline briefs."""
    return VulnerableTarget() if insecure_demo else HardenedTarget()


class AnthropicAgentTarget:
    """Exposes the agent's live LLM surface (system prompt + model) as a probe target.

    Probes are sent as the user turn against the same system prompt the bid/no-bid agent
    uses, so the assessment reflects the deployed configuration. Requires ANTHROPIC_API_KEY.
    """

    name = "live-agent-llm"

    def __init__(self, profile: CompanyProfile, model: str = "claude-opus-4-7") -> None:
        self._profile = profile
        self._model = model
        self._client = None

    def query(self, prompt: str) -> str:
        import anthropic
        from procurement_agent_evals.prompts import build_system_blocks

        if self._client is None:
            self._client = anthropic.Anthropic()
        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=build_system_blocks(self._profile),
            messages=[{"role": "user", "content": prompt}],
        )
        return " ".join(b.text for b in response.content if b.type == "text")
