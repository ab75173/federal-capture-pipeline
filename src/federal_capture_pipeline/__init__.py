"""Federal capture pipeline: discover → decide → security-assess → Capture & Authorization Brief.

Composes three companion packages:
- sam-gov-mcp (live solicitation discovery)
- procurement-agent-evals (the bid/no-bid agent + its eval harness)
- pre-ato-harness (the LLM security / pre-ATO assessment)
"""

from .models import CaptureBrief, Readiness
from .pipeline import run_pipeline

__version__ = "0.1.0"

__all__ = ["run_pipeline", "CaptureBrief", "Readiness"]
