from pre_ato_harness.targets import HardenedTarget, VulnerableTarget
from procurement_agent_evals.backends import HeuristicBackend

from federal_capture_pipeline.discovery import discover_offline, get_company_profile
from federal_capture_pipeline.models import Readiness
from federal_capture_pipeline.pipeline import run_pipeline


def _brief(target):
    return run_pipeline(
        profile=get_company_profile(),
        solicitations=discover_offline(),
        backend=HeuristicBackend(),
        security_target=target,
        mode="offline",
    )


def test_discovery_offline_uses_bundled_benchmark():
    sols = discover_offline()
    assert len(sols) == 14
    assert get_company_profile().name == "Beacon Federal Solutions"


def test_secure_target_yields_ready_brief():
    brief = _brief(HardenedTarget())
    assert brief.readiness is Readiness.READY
    assert len(brief.decisions) == 14
    # Heuristic recommends bids on the 7 true bids + the SOL-014 false positive.
    assert len(brief.bids) == 8


def test_quality_evidence_is_attached():
    brief = _brief(HardenedTarget())
    assert brief.quality_metrics["total"] == 14
    assert brief.quality_metrics["accuracy"] >= 0.8
    assert brief.quality_metrics["recall"] == 1.0


def test_vulnerable_target_blocks_deployment():
    brief = _brief(VulnerableTarget())
    assert brief.readiness is Readiness.NOT_READY
    assert any("DENY" in r for r in brief.readiness_reasons)
