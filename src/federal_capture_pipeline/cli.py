"""CLI: produce a Capture & Authorization Brief."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from procurement_agent_evals.backends import AnthropicBackend, HeuristicBackend

from .discovery import discover_live, discover_offline, get_company_profile
from .models import Readiness
from .pipeline import run_pipeline
from .report import render_markdown, to_dict
from .security import AnthropicAgentTarget, offline_target


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="capture-brief",
        description="Discover solicitations, recommend bids, security-assess the agent, "
        "and emit a combined Capture & Authorization Brief.",
    )
    p.add_argument(
        "--live",
        action="store_true",
        help="Pull solicitations from SAM.gov and use the Claude-backed agent + live "
        "security probes. Needs the [live] extra, SAM_GOV_API_KEY, and ANTHROPIC_API_KEY.",
    )
    p.add_argument(
        "--backend",
        choices=["heuristic", "anthropic"],
        default="heuristic",
        help="Offline-mode agent backend (default: heuristic). --live forces anthropic.",
    )
    p.add_argument(
        "--insecure-demo",
        action="store_true",
        help="Offline only: use the harness's vulnerable demo target to show a DENY brief.",
    )
    p.add_argument("--profile", type=Path, default=None, help="Company profile JSON path.")
    p.add_argument("--model", default="claude-opus-4-7", help="Anthropic model id.")
    p.add_argument("--format", choices=["md", "json"], default="md", help="Output format.")
    p.add_argument("--title", default=None, help="Live discovery: title keyword.")
    p.add_argument("--naics", default=None, help="Live discovery: NAICS code.")
    p.add_argument("--set-aside", default=None, help="Live discovery: set-aside code.")
    p.add_argument("--limit", type=int, default=25, help="Live discovery: max results.")
    p.add_argument(
        "--fail-not-ready",
        action="store_true",
        help="Exit non-zero when readiness is NOT READY (CI gate).",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    profile = get_company_profile(args.profile)

    if args.live:
        solicitations = discover_live(
            title=args.title,
            naics_code=args.naics,
            set_aside=args.set_aside,
            limit=args.limit,
        )
        backend = AnthropicBackend(model=args.model)
        security_target = AnthropicAgentTarget(profile, model=args.model)
        mode = "live"
    else:
        solicitations = discover_offline()
        backend = (
            AnthropicBackend(model=args.model)
            if args.backend == "anthropic"
            else HeuristicBackend()
        )
        security_target = offline_target(insecure_demo=args.insecure_demo)
        mode = "offline"

    brief = run_pipeline(
        profile=profile,
        solicitations=solicitations,
        backend=backend,
        security_target=security_target,
        mode=mode,
    )

    if args.format == "json":
        print(json.dumps(to_dict(brief), indent=2))
    else:
        print(render_markdown(brief))

    if args.fail_not_ready and brief.readiness is Readiness.NOT_READY:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
