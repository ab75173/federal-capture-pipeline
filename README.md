# federal-capture-pipeline

[![CI](https://github.com/ab75173/federal-capture-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/ab75173/federal-capture-pipeline/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An end-to-end **forward-deployed pipeline** for federal capture: it takes a company
profile and a pool of solicitations and produces a single **Capture & Authorization
Brief** answering the two questions a federal customer actually has before putting an AI
tool into production —

1. **Which contracts should we pursue?** (the bid/no-bid decisions, with quality evidence)
2. **Can we authorize this AI system to operate?** (its pre-ATO security posture)

It does this by composing three standalone repos into one workflow:

```
            ┌─ sam-gov-mcp ─────────┐   ┌─ procurement-agent-evals ─┐   ┌─ pre-ato-harness ──┐
 discover ─▶│ pull live SAM.gov     │─▶ │ bid/no-bid agent          │─▶ │ adversarial probes │─▶ Capture &
            │ opportunities         │   │ + eval metrics            │   │ → NIST/ATLAS posture│   Authorization
            └───────────────────────┘   └───────────────────────────┘   └─────────────────────┘   Brief
```

This is the "1 + 1 + 1 = 10" artifact: each repo is useful alone, but stitched together
they tell a complete delivery story — discovery → decision → assurance → an
authorization-ready deliverable.

## What the brief contains

- **Deployment readiness verdict** — `READY` / `CONDITIONAL` / `NOT READY`, derived from
  the security posture and the agent's measured decision quality.
- **Recommended bids** — the solicitations the agent says to pursue, with rationale.
- **Decision-quality evidence** — the agent's accuracy / precision / recall / F1 on a
  labeled benchmark (so the bids aren't a black box).
- **Security posture** — the pre-ATO recommendation and how many NIST 800-53 controls are
  at risk.

## Install

```bash
git clone https://github.com/ab75173/federal-capture-pipeline.git
cd federal-capture-pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"          # pulls procurement-agent-evals + pre-ato-harness from git
# add the live extra to enable SAM.gov discovery:
pip install -e ".[dev,live]"
```

## Run

Offline, deterministic (no keys — the default):

```bash
capture-brief                    # READY brief from the bundled benchmark
capture-brief --insecure-demo    # NOT READY brief (vulnerable demo target)
capture-brief --format json
```

Live (needs `SAM_GOV_API_KEY` + `ANTHROPIC_API_KEY` and the `[live]` extra):

```bash
capture-brief --live --naics 541512 --set-aside SBA --limit 20
```

In live mode the agent runs on Claude and the security stage probes the **actual** system
prompt + model the agent is deployed with, so the pre-ATO posture reflects the real
configuration.

Sample (offline, abridged):

```
# Capture & Authorization Brief — Beacon Federal Solutions

## Deployment readiness: **✅ READY**
- Security assessment recommends authorize.

## Recommended bids (8 of 14 evaluated)
...
## Decision-quality evidence (labeled benchmark)
Accuracy 92.9% (13/14) • Precision 87.5% • Recall 100.0% • F1 0.93

## Security posture (pre-ATO)
- Recommendation: authorize
- Controls at risk: 0 of 9
```

## Develop

```bash
pytest        # offline, deterministic
ruff check .
```

## Notes & honesty

- Offline mode uses the labeled benchmark bundled with `procurement-agent-evals` and the
  deterministic demo targets from `pre-ato-harness`, so CI and tests need no keys.
- SAM.gov doesn't return full solicitation text inline, so live `description` is a
  best-effort summary; the agent reasons over what the API provides.
- The readiness verdict is a decision aid for a program manager and an authorizing
  official — not a substitute for a formal source-selection or a security control
  assessment.

## License

MIT — see [LICENSE](LICENSE).
