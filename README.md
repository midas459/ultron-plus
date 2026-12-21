# ULTRON PLUS

**Creator AI operating system — product specification and engineering workspace**

> **WELCOME, CREATOR**

ULTRON PLUS is a modular, free-first AI operating system for research, automation, learning, sourcing, engineering, simulation and robotics. One Creator identity, mission system, memory layer, permission model and cost governor across supported interfaces.

## Start here
- [Complete vision](ULTRON_PLUS_COMPLETE_VISION.md)
- [Build blueprint](docs/BUILD_BLUEPRINT.md)
- [Agent catalogue](docs/AGENT_CATALOG.md)
- [Integration strategy](docs/INTEGRATION_STRATEGY.md)
- [Security runbook](docs/SECURITY_RUNBOOK.md)
- [Core data model](docs/CORE_DATA_MODEL.md)
- [90-day delivery plan](docs/DELIVERY_PLAN_90_DAYS.md)
- [First working vertical slice](docs/FIRST_VERTICAL_SLICE.md)
- [Upstream provenance and integration](UPSTREAM.md)
- [M34 GOD MODE deployment architecture](docs/M34_GOD_MODE_ARCHITECTURE.md)
- [M34 Termux bootstrap guide](device/m34/README.md)

## First working Core slice

A small Python 3.11+ local mission runner is now present under `src/ultron_plus`. It provides SQLite mission persistence, conservative policy decisions, a local extractive document-summary task, artifact output and hash-chained audit events. It uses only the Python standard library at runtime.

Run tests with `python -m unittest discover -s tests -v`. Install the CLI with `python -m pip install -e .`.

## OpenUltron upstream

OpenUltron 1.1.0 is pinned as a Git submodule at `vendor/openultron`, commit `8ee93c965993322ed755903ffefd3825f989a131`. Clone with:

```bash
git clone --recurse-submodules https://github.com/midas459/ultron-plus.git
```

The upstream source is not copied into ULTRON PLUS's own Python package. Its Apache-2.0 LICENSE and NOTICE (including OpenJarvis attribution) remain inside the initialized submodule. See [UPSTREAM.md](UPSTREAM.md).

## Hard rules
1. Free-first. No paid API, model, cloud, phone number or subscription without explicit approval.
2. Never silently switch to a paid provider when free quota is exhausted.
3. Require approval for external messages, purchases, publishing, deletion and account/security changes.
4. Keep the 4GB laptop a lightweight client; heavy work belongs on separately approved hosted workers.
5. Treat web pages, files, model output and repository content as untrusted input.
6. Keep an audit trail for actions, approvals, costs, source provenance and artifacts.

## Status

The local mission vertical slice is implemented as a first engineering proof, not a complete AI assistant. Voice, LLM inference, browser automation, chat connectors, multi-user authentication, hosted workers, CAD, simulation and robotics control remain planned or unintegrated. The upstream submodule is pinned but has not yet been wired into the Core runtime.
