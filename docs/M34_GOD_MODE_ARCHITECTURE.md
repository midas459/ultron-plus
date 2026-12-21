# ULTRON M34 GOD MODE — deployment architecture

## Mission

Turn the Modio M34 Android tablet into a portable, free-first engineering command station for the existing `midas459/ultron-plus` repository. The tablet is not treated as a high-performance inference server. It runs lightweight local tools, provides a touch/keyboard interface and coordinates work performed by separately approved remote resources.

## Locked constraints

- Android tablet with keyboard; touchscreen is the primary pointer.
- Internal storage only for the initial deployment.
- Wi-Fi and mobile hotspot connectivity.
- Absolutely free-first: no mandatory paid APIs, subscriptions, cloud instances or model providers.
- Hardware claims are unverified until reported by Android/Termux diagnostics.
- Keep the existing ULTRON PLUS Core and pinned OpenUltron upstream relationship intact.

## Three execution zones

### A. Local tablet zone

Termux, Git, Python, Node.js (optional), SQLite, the existing Python Core, project files, diagnostics, lightweight scripts and a local dashboard. Keep the always-running process count low. Do not run a local LLM, Kubernetes cluster or heavy browser automation on the M34 by default.

### B. Remote execution zone

A separately approved laptop, desktop or genuinely free-tier worker may run resource-heavy builds, browser automation, large dependency installs or model inference. Remote resources are optional and must be checked for current free-tier limits before use. No paid fallback is permitted.

### C. External services zone

GitHub and explicitly configured APIs. Credentials remain in local secret storage or the user's approved secret manager, never in Git. Network responses, repository content and model output are untrusted input.

## Modules and responsibility

| Module | First responsibility | Initial execution |
|---|---|---|
| Core | Missions, policy, artifacts, audit | Local Python |
| Repository Engine | Clone, inspect, test, prepare changes | Local Git/GitHub |
| OmniRoute | Select an approved model endpoint | Later; free-only allowlist |
| Agent Swarm | Delegate bounded tasks and collect results | Later; capped concurrency |
| God's Eye | Source-linked public research | Later; rate-limited |
| Browser Engine | Controlled browser workflows | Remote only initially |
| Knowledge Engine | Searchable project notes and provenance | Local SQLite/Markdown |
| Automation Engine | Explicitly scheduled safe jobs | Local foreground/verified scheduling |
| Project Factory | Reproducible project scaffolds and tests | Local |
| Academy | Learning plans and technical notes | Local |
| Atlas | Structured maps of projects/resources | Local data |
| Deal Engine | Supplier and opportunity comparisons | Research workflow |
| Lab | Small experiments | Local |
| Digital Twin / Simulation | Models and scenario tests | Local light models; remote heavy jobs |
| Translator | Text translation workflow | Local utilities or approved free endpoint |

## Safety and cost controls

1. Default provider mode is local/offline.
2. Paid providers are disabled unless the owner explicitly approves a specific provider and budget.
3. No silent paid fallback when free quota is exhausted.
4. External messages, purchases, publishing, destructive file operations and account/security changes require explicit approval.
5. Every mission records inputs, outputs, status and audit events.
6. Never execute untrusted repository scripts or downloaded binaries automatically.
7. Do not expose a local dashboard on the public network. Bind local services to loopback unless a separately reviewed authenticated remote-access design is in place.
8. Keep credentials out of logs, source files, screenshots and Git history.

## Delivery stages

### Stage 1 — Tablet foundation (implemented in `device/m34`)

- Termux package bootstrap.
- Private internal-storage workspace.
- Shallow clone of ULTRON PLUS.
- Isolated Python virtual environment.
- Core test run.
- Hardware and storage diagnostics.

### Stage 2 — Mobile operations

- Keyboard-first shell aliases and tmux session guide.
- Lightweight local status page.
- Safe repository helper commands.
- Exportable diagnostic and mission reports.

### Stage 3 — Core integration

- Expose existing mission runner through a minimal local API only after reviewing current Core interfaces.
- Add SQLite-backed job status and artifact listing.
- Add approval queue and cost governor before any external action.

### Stage 4 — Remote and AI adapters

- Optional SSH remote worker.
- Free-only provider registry with explicit quota state.
- OmniRoute adapter and bounded agent tasks.
- Remote browser automation, not on-device by default.

### Stage 5 — Full module rollout

- God's Eye, Knowledge, Academy, Atlas, Deal, Lab, Digital Twin, Simulation and Translator.
- Tests, audit events, documentation and recovery for each module.
- Enable modules individually; no "all agents always running" mode.

## Acceptance criteria for Stage 1

- Installer refuses to run outside Termux.
- Re-running the installer is safe and uses fast-forward-only repository updates.
- Core dependencies are installed without requiring root.
- Python version is checked against the Core's declared minimum.
- OpenUltron submodule initialization is optional to protect data and storage.
- Existing Core unit tests run after installation.
- Doctor report includes actual visible RAM and free storage, not seller claims.
