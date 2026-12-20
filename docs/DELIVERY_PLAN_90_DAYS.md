# ULTRON PLUS — 90-Day Delivery Plan

**Planning baseline:** one small developer/operator, free-first infrastructure, and a 4GB laptop as the primary client. Dates begin when implementation actually starts; this is a sequence, not a claim of work already completed.

## Days 1–15 — Foundation and audit
**Deliverables**
- Confirm product scope and module boundaries.
- Import reviewed OpenUltron source at a pinned commit.
- Preserve upstream and third-party notices.
- Create threat model, dependency inventory and initial SBOM.
- Establish repository CI: formatting, lint, unit tests, secret scan and license report.
- Define API schemas and policy decision contract.

**Exit criteria**
- Reproducible clean checkout and setup.
- No credentials committed.
- Upstream attribution is complete.
- A documented list of imported versus original files.

## Days 16–30 — Core vertical slice
**Deliverables**
- Creator authentication adapter.
- Mission create/read/cancel lifecycle.
- Policy engine with allow/deny/approval-required/defer.
- Audit event store and artifact registry.
- One read-only document summarization worker.
- Basic web control room.

**Exit criteria**
- End-to-end safe mission passes.
- Policy tests prove a worker cannot self-approve.
- Event history and output provenance can be inspected.
- App runs locally without paid credentials.

## Days 31–45 — Routing and lightweight client
**Deliverables**
- Provider adapter interface.
- Cost governor and free-quota checks.
- Lightweight client and offline queue.
- Approval inbox and scoped approval token.
- Resource and network limits for workers.

**Exit criteria**
- Exhausted/unknown quota blocks provider execution.
- No silent paid fallback.
- 4GB client memory profile measured and documented.
- Reconnect does not duplicate external actions.

## Days 46–60 — Intelligence modules
**Deliverables**
- God's Eye public-source monitor with source registry.
- Global Sourcing and Deal Hunter research pipeline.
- Knowledge graph draft and review workflow.
- Translation and report artifact generation.

**Exit criteria**
- Every claim links to source and retrieval time.
- Supplier facts are labelled verified/unverified.
- Site policies and rate limits are respected.
- External outreach remains approval-gated.

## Days 61–75 — Engineering modules
**Deliverables**
- Sculpta design brief and parametric CAD export path.
- BOM and prototype task planner.
- Digital Twin schema and simulation worker interface.
- Robotics safety boundary and simulation-first workflow.

**Exit criteria**
- No physical actuation without explicit approval and safety interlocks.
- Simulation outputs are versioned and reproducible.
- CAD/BOM artifacts include units and provenance.

## Days 76–90 — Reliability and release candidate
**Deliverables**
- Agent benchmark suite and policy regression pack.
- Mission replay for safe deterministic tasks.
- Backup/restore drill and incident runbooks.
- License ledger and release documentation.
- Beta package and known-limitations register.

**Exit criteria**
- Critical security tests pass.
- Rollback and restore are demonstrated.
- No unapproved paid action path.
- Release notes distinguish implemented, experimental and planned features.

## Risk register
| Risk | Mitigation |
|---|---|
| Free tiers change or disappear | quota probes, hard stops, queue and report |
| 4GB hardware cannot run heavy workloads | thin client, remote worker only with approval |
| Upstream integration conflicts | pin source, import separately, document adapter boundary |
| Scope too broad | vertical slices and measurable acceptance gates |
| License incompatibility | audit exact versions before adoption |
| Browser automation breaks | reliability tests and manual fallback |
| Robotics causes physical harm | simulation-first, supervised testing, physical E-stop |
