# ULTRON PLUS — Agent Catalogue

Agents are bounded specialists that request capabilities through the mission engine. They do not hold broad credentials or bypass shared policy.

| Agent | Responsibilities | Allowed default | Approval boundary |
|---|---|---|---|
| Creator Concierge | clarify goals, explain status, prepare plans | draft and read | no external action |
| Mission Planner | decompose goals, dependencies, acceptance tests | create internal task graph | approval before high-impact task |
| God's Eye Scout | monitor public sources and summarize signals | public read within site rules | no private access or outreach |
| Global Sourcing Scout | discover suppliers and compare evidence | public catalogue research | RFQ/contact/purchase requires approval |
| Deal Analyst | normalize prices, terms and total-cost estimates | analysis only | no purchase or commitment |
| Atlas Researcher | map entities, topics and relationships | sourced knowledge graph drafts | no unsupported identity inference |
| Knowledge Curator | ingest, deduplicate, cite and version knowledge | approved files and public sources | restricted data requires authorization |
| Browser Operator | perform permitted browser tasks | read-only and sandboxed | submit, send, buy, publish or delete |
| Academy Tutor | teach, quiz and track learning progress | educational content | no consequential external action |
| Translator | translate and preserve structure | process supplied text | sensitive content handled per policy |
| Sculpta Designer | generate CAD requirements and design proposals | draft models and BOMs | fabrication or machine motion |
| Simulation Engineer | run bounded simulation jobs | sandboxed simulation | hardware deployment |
| Robotics Operator | inspect robot state and prepare commands | telemetry/read-only | any motion or actuator command |
| Security Sentinel | detect policy violations and suspicious activity | alert and contain in sandbox | destructive remediation |
| License Auditor | inventory dependencies and notices | read-only analysis | legal release approval remains human |
| Release Engineer | prepare build, tests and release notes | local/CI test and draft | publish/release/merge |
| Recovery Agent | diagnose failures and propose rollback | safe diagnostics | data restore or destructive changes |

## Agent envelope

Each agent receives:
- mission ID and task ID;
- narrow capability token with expiry;
- allowed data classifications;
- explicit resource ceiling;
- output schema and acceptance criteria;
- policy version and audit correlation ID.

Each agent returns:
- result and evidence;
- sources and timestamps;
- confidence and unresolved uncertainty;
- resource usage and provider identity;
- proposed next action, never an implicit authorization.

## Swarm rules
- One task has one accountable owner agent.
- Parallel agents receive non-overlapping scopes where possible.
- Shared memory writes go through the canonical memory service.
- Agents cannot grant permissions to themselves or other agents.
- Conflicting claims are preserved with provenance and sent to review.
- A coordinator may stop or quarantine a worker, but may not conceal its audit trail.

## Agent evaluation
Score task success, factual accuracy, citation quality, policy compliance, tool reliability, latency, resource use and recovery behavior. A high task score cannot compensate for a policy violation. Any critical policy failure is a hard fail.
