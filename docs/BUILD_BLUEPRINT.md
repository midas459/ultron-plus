# ULTRON PLUS — Build Blueprint

**Status:** implementation plan, not a claim that these components already exist.

## 1. Product boundaries

ULTRON PLUS is one platform with multiple experiences, not a collection of disconnected bots. The Creator identity, mission state, permissions, memory, cost governor and audit history are shared by every client and module.

### Main planes
- **Experience plane:** web control room, lightweight desktop client, mobile web, approved chat connectors, voice interface where available.
- **Core plane:** identity, mission engine, policy engine, memory, routing, cost governor, event log, artifact registry.
- **Capability plane:** research, sourcing, knowledge, browser, learning, CAD, simulation, robotics and translation modules.
- **Execution plane:** isolated tool workers and provider adapters.
- **Trust plane:** approvals, secrets, provenance, safety tests, license inventory and monitoring.

## 2. Recommended repository layout

```text
ultron-plus/
  apps/
    control-room/          # responsive web UI
    lightweight-client/    # low-memory client and local bridge
  services/
    api/                   # authenticated application API
    mission-engine/        # mission lifecycle and task graph
    policy-engine/         # permissions and approvals
    memory-service/        # canonical memory and retrieval
    model-router/          # provider adapters and routing
    cost-governor/         # quotas, budgets and hard stops
    artifact-service/      # generated outputs and provenance
    audit-service/         # append-only event records
  modules/
    gods-eye/
    global-sourcing/
    deal-hunter/
    atlas/
    academy/
    sc ulpta/              # rename directory to scul pta when creating; placeholder only
    digital-twin/
    simulation-lab/
    translator/
  workers/
    browser/
    research/
    document/
    simulation/
  packages/
    contracts/
    sdk/
    policy-testkit/
  infra/
    local/
    hosted/
  docs/
  tests/
```

The module directory names above are illustrative. Normalize the Sculpta directory spelling to `sculpta/` in the actual implementation. Avoid creating empty folders just to make the tree look complete.

## 3. Service contracts

### Mission API
- `POST /missions`: create a mission with goal, constraints and requested capabilities.
- `GET /missions/{id}`: inspect state, task graph, approvals and outputs.
- `POST /missions/{id}/cancel`: request cancellation.
- `POST /missions/{id}/approve`: approve one exact pending action; approval is scoped and expires.
- `GET /missions/{id}/events`: read redacted event history.

### Policy decision
Every tool invocation asks the policy engine for a decision:
- `allow`: low-risk action within explicit policy.
- `deny`: forbidden, unauthorized or out-of-scope action.
- `approval_required`: action is held until the Creator approves the exact action.
- `defer`: missing context, quota or provider availability; queue or ask.

The tool worker must not be able to override the policy engine.

### Provider adapter
Each adapter declares supported modalities, region, data handling, quota source, pricing class, rate limits, health and capabilities. A provider with unknown price or quota is treated as unavailable for automatic execution.

## 4. Mission lifecycle

```text
DRAFT → VALIDATING → READY → RUNNING → VERIFYING → COMPLETED
                    ↘ NEEDS_APPROVAL ↗
RUNNING → PAUSED / WAITING_FOR_QUOTA / FAILED / CANCELLED
FAILED → RECOVERY_REVIEW → READY (only after a safe recovery decision)
```

Every transition emits an event. A mission cannot mark itself complete merely because an agent says it is done; acceptance checks must pass.

## 5. First vertical slice

1. Creator signs in.
2. Creator creates a low-risk mission: summarize a supplied public document.
3. Mission engine validates schema and limits.
4. Policy engine authorizes read-only processing.
5. Worker processes the input in a bounded environment.
6. Verifier checks output format and source references.
7. Artifact service stores the result and provenance.
8. Audit service records the run, tool, policy decision and resource use.
9. UI shows completion or a precise failure.

## 6. Engineering principles
- Modular monolith first; split services only when deployment or isolation requires it.
- Typed request/response contracts and versioned schemas.
- Idempotency keys for external actions.
- Timeouts, cancellation and bounded retries.
- No secrets in prompts, logs, telemetry or generated artifacts.
- Feature flags and per-module kill switches.
- No automatic dependency upgrades or auto-merge.
- Keep local development usable without paid credentials.

## 7. Performance tiers
- **Tier 0 — 4GB client:** UI, encrypted session, small cache, queue and lightweight local utilities.
- **Tier 1 — free/low-cost worker:** small jobs only when current quota is verified and the user has approved the host.
- **Tier 2 — approved hosted worker:** browser, heavy inference, simulation and batch processing; off by default.
- **Tier 3 — physical lab:** robotics hardware actions require separate safety checks and physical emergency stop.

Never assume that a provider's advertised free tier is permanent or sufficient.
