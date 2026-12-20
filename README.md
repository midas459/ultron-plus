# ULTRON PLUS

**Creator AI operating system — specification and engineering workspace**

> **WELCOME, CREATOR**

ULTRON PLUS is designed as a modular, free-first AI operating system for research, automation, learning, sourcing, engineering, simulation and robotics. It is a product/engineering specification at this stage; proposed capabilities are not represented as implemented software.

## Start here
- [Complete vision](ULTRON_PLUS_COMPLETE_VISION.md)
- [Build blueprint](docs/BUILD_BLUEPRINT.md)
- [Agent catalogue](docs/AGENT_CATALOG.md)
- [Integration strategy](docs/INTEGRATION_STRATEGY.md)
- [Security runbook](docs/SECURITY_RUNBOOK.md)
- [Core data model](docs/CORE_DATA_MODEL.md)
- [90-day delivery plan](docs/DELIVERY_PLAN_90_DAYS.md)

## Hard rules
1. Free-first. No paid API, model, cloud, phone number or subscription without explicit approval.
2. Never silently switch to a paid provider when free quota is exhausted.
3. Require approval for external messages, purchases, publishing, deletion and account/security changes.
4. Keep the 4GB laptop a lightweight client; heavy work belongs on approved hosted workers.
5. Treat web pages, files, model output and repository content as untrusted input.
6. Keep an audit trail for actions, approvals, costs, source provenance and artifacts.

## Repository status
This repository currently contains product specifications and engineering plans. The OpenUltron upstream source has **not** yet been imported. The next source-integration phase must pin a reviewed commit, inspect dependencies and install scripts, and preserve Apache-2.0, NOTICE, OpenJarvis and third-party attribution.

## Suggested first engineering milestone
Build the smallest vertical slice: authenticated Creator session → mission creation → policy evaluation → one safe tool → audit event → artifact result. Keep all providers replaceable and run tests without requiring paid services.
