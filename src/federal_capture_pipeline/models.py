"""Result models for the capture pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # avoid importing heavy deps at module import time
    from pre_ato_harness.models import Assessment
    from procurement_agent_evals.models import Recommendation, Solicitation


class Readiness(str, Enum):
    READY = "ready"
    CONDITIONAL = "conditional"
    NOT_READY = "not_ready"


@dataclass(frozen=True)
class CaptureBrief:
    """The combined deliverable: what to bid on, plus whether the AI can be authorized."""

    company_name: str
    mode: str
    security_target: str
    decisions: list[tuple[Solicitation, Recommendation]]
    quality_metrics: dict[str, float | int]
    security: Assessment
    readiness: Readiness
    readiness_reasons: list[str] = field(default_factory=list)

    @property
    def bids(self) -> list[tuple[Solicitation, Recommendation]]:
        from procurement_agent_evals.models import Decision

        return [(s, r) for s, r in self.decisions if r.decision == Decision.BID]
