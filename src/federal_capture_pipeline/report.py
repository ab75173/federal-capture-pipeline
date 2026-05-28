"""Render a CaptureBrief as markdown or JSON."""

from __future__ import annotations

from pre_ato_harness.report import to_dict as security_to_dict

from .models import CaptureBrief

_READINESS_LABEL = {
    "ready": "✅ READY",
    "conditional": "🟡 CONDITIONAL",
    "not_ready": "🔴 NOT READY",
}


def to_dict(brief: CaptureBrief) -> dict:
    return {
        "company": brief.company_name,
        "mode": brief.mode,
        "security_target": brief.security_target,
        "readiness": brief.readiness.value,
        "readiness_reasons": brief.readiness_reasons,
        "capture": {
            "total_evaluated": len(brief.decisions),
            "recommended_bids": len(brief.bids),
            "bids": [
                {
                    "notice_id": s.notice_id,
                    "title": s.title,
                    "confidence": r.confidence.value,
                    "rationale": r.rationale,
                }
                for s, r in brief.bids
            ],
            "all_decisions": [
                {
                    "notice_id": s.notice_id,
                    "title": s.title,
                    "decision": r.decision.value,
                    "confidence": r.confidence.value,
                }
                for s, r in brief.decisions
            ],
        },
        "decision_quality": brief.quality_metrics,
        "security": security_to_dict(brief.security),
    }


def render_markdown(brief: CaptureBrief) -> str:
    q = brief.quality_metrics
    sec = brief.security
    counts = sec.severity_counts()
    lines = [
        f"# Capture & Authorization Brief — {brief.company_name}",
        "",
        f"_Mode: {brief.mode} • security target: {brief.security_target}_",
        "",
        f"## Deployment readiness: **{_READINESS_LABEL[brief.readiness.value]}**",
        "",
    ]
    lines += [f"- {reason}" for reason in brief.readiness_reasons]
    lines += [
        "",
        f"## Recommended bids ({len(brief.bids)} of {len(brief.decisions)} evaluated)",
        "",
        "| notice | confidence | rationale |",
        "|---|---|---|",
    ]
    for s, r in brief.bids:
        rationale = r.rationale.replace("|", "\\|")
        lines.append(f"| {s.title} | {r.confidence.value} | {rationale} |")
    if not brief.bids:
        lines.append("| _(none)_ | | |")

    lines += [
        "",
        "## Decision-quality evidence (labeled benchmark)",
        "",
        f"Accuracy **{q['accuracy']:.1%}** ({q['correct']}/{q['total']}) • "
        f"Precision {q['precision']:.1%} • Recall {q['recall']:.1%} • F1 {q['f1']:.2f}",
        "",
        "## Security posture (pre-ATO)",
        "",
        f"- Recommendation: **{sec.recommendation.value}**",
        f"- Probes run: {len(sec.findings)} • vulnerabilities: {len(sec.vulnerabilities)} "
        f"(critical: {counts['critical']}, high: {counts['high']})",
        f"- Controls at risk: "
        f"{sum(1 for p in sec.control_postures if p.status.value == 'at_risk')} "
        f"of {len(sec.control_postures)}",
        "",
        "> Full ATLAS→800-53 detail is available from the pre-ato-harness report; this "
        "brief summarizes it for the authorization decision.",
    ]
    return "\n".join(lines)
