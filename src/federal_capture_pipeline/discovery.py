"""Stage 1 — discover solicitations and the company profile.

Offline reuses the labeled dataset bundled with ``procurement-agent-evals``. Live pulls
from SAM.gov via ``sam-gov-mcp`` (requires the ``[live]`` extra and SAM_GOV_API_KEY).
"""

from __future__ import annotations

from pathlib import Path

from procurement_agent_evals.dataset import (
    default_company_profile,
    default_examples,
    load_company_profile,
)
from procurement_agent_evals.models import CompanyProfile, Solicitation


def get_company_profile(path: str | Path | None = None) -> CompanyProfile:
    return load_company_profile(path) if path else default_company_profile()


def discover_offline() -> list[Solicitation]:
    """Solicitations from the bundled labeled benchmark."""
    return [ex.solicitation for ex in default_examples()]


def discover_live(
    *,
    title: str | None = None,
    naics_code: str | None = None,
    set_aside: str | None = None,
    limit: int = 25,
) -> list[Solicitation]:
    """Solicitations from SAM.gov. Requires the ``[live]`` extra and SAM_GOV_API_KEY.

    SAM.gov does not return full solicitation text inline, so ``description`` is a
    best-effort summary built from the title and notice type.
    """
    import asyncio
    import os

    try:
        from sam_gov_mcp.client import SamGovClient
    except ImportError as exc:  # pragma: no cover - exercised only in live mode
        raise RuntimeError(
            "Live discovery needs the companion server: pip install '.[live]'"
        ) from exc

    async def _fetch() -> dict:
        async with SamGovClient(os.environ.get("SAM_GOV_API_KEY", "")) as client:
            return await client.search_opportunities(
                title=title, naics_code=naics_code, set_aside=set_aside, limit=limit
            )

    payload = asyncio.run(_fetch())
    solicitations: list[Solicitation] = []
    for opp in payload.get("opportunities", []):
        notice_type = opp.get("notice_type") or "unspecified"
        solicitations.append(
            Solicitation(
                notice_id=opp.get("notice_id", ""),
                title=opp.get("title", ""),
                description=f"{opp.get('title', '')} (notice type: {notice_type}).",
                agency=opp.get("agency"),
                notice_type=opp.get("notice_type"),
                set_aside_code=opp.get("set_aside_code"),
                naics_code=opp.get("naics_code"),
                response_deadline=opp.get("response_deadline"),
            )
        )
    return solicitations
