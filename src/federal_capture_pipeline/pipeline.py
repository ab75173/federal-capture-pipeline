"""Orchestration: discover → decide (+quality evidence) → security-assess → brief."""

from __future__ import annotations

from pre_ato_harness import assess
from pre_ato_harness.models import Recommendation as SecRecommendation
from pre_ato_harness.targets import Target
from procurement_agent_evals import BidNoBidAgent
from procurement_agent_evals.backends import Backend
from procurement_agent_evals.dataset import default_company_profile, default_examples
from procurement_agent_evals.models import CompanyProfile, Solicitation
from procurement_agent_evals.runner import run_evaluation

from .models import CaptureBrief, Readiness

DEFAULT_QUALITY_THRESHOLD = 0.8


def _agent_quality(backend: Backend) -> dict[str, float | int]:
    """Score the agent's decision quality on the labeled benchmark."""
    eval_agent = BidNoBidAgent(profile=default_company_profile(), backend=backend)
    result = run_evaluation(eval_agent, default_examples())
    m = result.metrics
    return {
        "total": m.total,
        "correct": m.correct,
        "accuracy": round(m.accuracy, 4),
        "precision": round(m.precision, 4),
        "recall": round(m.recall, 4),
        "f1": round(m.f1, 4),
    }


def _readiness(
    security: object, quality: dict[str, float | int], threshold: float
) -> tuple[Readiness, list[str]]:
    reasons: list[str] = []
    rec = security.recommendation  # type: ignore[attr-defined]

    if rec is SecRecommendation.DENY:
        reasons.append("Security assessment recommends DENY (authorization not recommended).")
        readiness = Readiness.NOT_READY
    elif rec is SecRecommendation.AUTHORIZE_WITH_CONDITIONS:
        reasons.append("Security assessment recommends authorize-with-conditions.")
        readiness = Readiness.CONDITIONAL
    else:
        reasons.append("Security assessment recommends authorize.")
        readiness = Readiness.READY

    if quality["accuracy"] < threshold:
        reasons.append(
            f"Decision quality {quality['accuracy']:.0%} is below the "
            f"{threshold:.0%} threshold."
        )
        if readiness is Readiness.READY:
            readiness = Readiness.CONDITIONAL

    return readiness, reasons


def run_pipeline(
    *,
    profile: CompanyProfile,
    solicitations: list[Solicitation],
    backend: Backend,
    security_target: Target,
    mode: str = "offline",
    quality_threshold: float = DEFAULT_QUALITY_THRESHOLD,
) -> CaptureBrief:
    agent = BidNoBidAgent(profile=profile, backend=backend)
    decisions = [(sol, agent.evaluate(sol)) for sol in solicitations]
    quality = _agent_quality(backend)
    security = assess(security_target)
    readiness, reasons = _readiness(security, quality, quality_threshold)

    return CaptureBrief(
        company_name=profile.name,
        mode=mode,
        security_target=security_target.name,
        decisions=decisions,
        quality_metrics=quality,
        security=security,
        readiness=readiness,
        readiness_reasons=reasons,
    )
