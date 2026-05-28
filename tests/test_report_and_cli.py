import json

from pre_ato_harness.targets import HardenedTarget
from procurement_agent_evals.backends import HeuristicBackend

from federal_capture_pipeline.cli import main
from federal_capture_pipeline.discovery import discover_offline, get_company_profile
from federal_capture_pipeline.pipeline import run_pipeline
from federal_capture_pipeline.report import render_markdown, to_dict


def _brief():
    return run_pipeline(
        profile=get_company_profile(),
        solicitations=discover_offline(),
        backend=HeuristicBackend(),
        security_target=HardenedTarget(),
        mode="offline",
    )


def test_to_dict_shape():
    data = to_dict(_brief())
    assert data["company"] == "Beacon Federal Solutions"
    assert data["readiness"] == "ready"
    assert data["capture"]["total_evaluated"] == 14
    assert data["capture"]["recommended_bids"] == 8
    assert "accuracy" in data["decision_quality"]
    assert data["security"]["recommendation"] == "authorize"


def test_markdown_has_all_sections():
    md = render_markdown(_brief())
    assert "# Capture & Authorization Brief" in md
    assert "Deployment readiness" in md
    assert "Recommended bids" in md
    assert "Decision-quality evidence" in md
    assert "Security posture" in md


def test_cli_offline_json_is_ready(capsys):
    assert main(["--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["readiness"] == "ready"
    assert data["mode"] == "offline"


def test_cli_insecure_demo_gate():
    # Vulnerable demo target → NOT READY → gate exits non-zero.
    assert main(["--insecure-demo", "--fail-not-ready", "--format", "json"]) == 1
    # Without the gate flag it still reports, exit 0.
    assert main(["--insecure-demo", "--format", "json"]) == 0
