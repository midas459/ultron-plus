# ULTRON PLUS M34 — Complete Foundation

**WELCOME, CREATOR.**

This repository is the canonical ULTRON PLUS project. The M34 build is a lightweight Android/Termux deployment profile over the existing Python Core. It is not a replacement Android operating system.

## M34 first setup

Install Termux from F-Droid, then in Termux:

```bash
pkg update -y && pkg upgrade -y
pkg install -y python git
termux-setup-storage
git clone --branch feat/m34-complete-plugin-foundation --recurse-submodules https://github.com/midas459/ultron-plus.git
cd ultron-plus
bash scripts/m34-install.sh
python -m ultron_plus.m34_server
```

The 4GB tablet should run the Core, catalog, local mission utilities and responsive browser interface. Heavy browser automation, large models, MuJoCo, FreeCAD and ROS 2 belong on an optional separately approved desktop/remote worker unless the actual device environment proves compatible.

## Plugin catalog

`config/plugin-catalog.json` defines the 100-plugin master directory. Each record contains identity, version, category, capability, permissions, dependencies, configuration schema, health-check declaration, deployment tier and cost class. Catalog entries are specifications, not operational connectors. The PluginCatalog validates and lists manifests; it does not install arbitrary packages or run plugin code.

Run:

```bash
python -m ultron_plus.plugins list
python -m ultron_plus.plugins list --category infrastructure-integrations
python -m ultron_plus.plugins show supabase
python -m ultron_plus.m34_server
# Open http://127.0.0.1:8765 in the tablet browser
```

## Security and cost

- No paid APIs, models, cloud, subscriptions or phone services are enabled by default.
- Unknown or non-zero cost requires explicit approval.
- Network and external account access must be implemented through reviewed adapters.
- Do not put API keys in the catalog, source code, logs or Git.
- Third-party code must be reviewed and isolated; Wasmtime is a possible sandbox runtime, not a blanket guarantee.
- Consequential actions require exact-action approval through the central policy layer.

## Current implementation boundary

The existing SQLite mission Core remains the foundation. The M34 build includes a validated 100-entry master plugin catalogue, two workspace extensions, a persistent plugin lifecycle manager, a local Creator dashboard, a SQLite health adapter, a read-only Obsidian Markdown vault adapter and a local Qwen-compatible Model Router adapter. Notion, Supabase, hosted model providers, browser automation, CAD, simulation and robotics remain specifications until their adapters, credentials or host software, compatibility checks and tests are delivered.

## Workspace extensions

Obsidian and Notion are tracked as two additional workspace extensions alongside the 100 numbered master-directory plugins. Obsidian has a read-only local Markdown vault adapter. Notion remains a specified optional network connector and is not yet implemented.

## Plugin Manager operations

The M34 dashboard includes persistent plugin metadata, configuration, permission grants/revocation, health checks, enable/disable controls and a pending approval inbox. Runtime state is stored in the local plugins.sqlite3 database beside the Core database.

The lifecycle is default-deny:
- A plugin starts disabled.
- Grant only permissions declared by its manifest.
- Configuration accepts bounded scalar settings and rejects secret-like keys. Store credentials in protected environment settings, never in the plugin database or Git.
- Health checks report adapter_missing until an adapter is registered; registered adapters must pass health checks.
- Enablement is refused without a healthy adapter and all declared permission grants.
- Plugins requiring network or external-account access create an approval request.
- Revoking a required permission disables the plugin.
- Approval resolution rechecks adapter availability and permissions.

Current M34 registers three adapters: SQLite, read-only Obsidian and the loopback-only local Qwen Model Router. The remaining catalogue entries are inactive specifications until their real adapters are implemented and tested.

## Local API

- GET /api/plugins — all 100 master entries plus two workspace extensions and runtime state.
- GET /api/approvals — pending approval requests.
- GET /api/status — local profile and audit-chain verification.
- POST /api/plugins/{id}/configure — store non-secret scalar configuration.
- POST /api/plugins/{id}/permissions/grant — grant one manifest-declared permission.
- POST /api/plugins/{id}/permissions/revoke — revoke a permission.
- POST /api/plugins/{id}/health — run the registered adapter health check, or report adapter_missing.
- POST /api/plugins/{id}/enable — enable only when adapter and permission requirements are met.
- POST /api/plugins/{id}/disable — disable a plugin.
- POST /api/approvals/{id}/resolve — approve or reject a pending action.
- GET /api/obsidian/notes — list Markdown notes after Obsidian is enabled.
- GET /api/obsidian/note?path=... — read a Markdown note inside the configured vault.
- POST /api/obsidian/search — search note contents inside the configured vault.

## First local adapters

Three reviewed adapters are registered by the M34 server:

- SQLite: checks the existing Core database using SQLite quick_check. It can be health-checked and enabled after granting its declared local_read permission.
- Obsidian: read-only Markdown vault adapter. Configure the vault path in Plugin Manager, grant local_files, run health check, then enable. The path must be inside Termux home or Termux shared storage. The connector supports listing notes, reading an individual Markdown note and searching note text. It does not create or modify notes.
- Model Router: local Qwen text chat through a loopback-only llama.cpp server. Install and start the local model using the Local AI instructions below, grant local_read, run health check, then enable. It has no cloud fallback.

The Obsidian connector is local-only and performs no network requests. No Notion, Supabase, AI-provider, browser automation, CAD, physics or robotics adapters are registered in this M34 release.

### Configure Obsidian on Termux

1. Run termux-setup-storage and approve Android storage access.
2. Keep the vault in Termux home or shared storage (for example, under ~/storage/shared/Documents).
3. In Plugin Manager, choose Configure for Obsidian and enter JSON such as {"vault_path":"~/storage/shared/Documents/CreatorVault"}; replace the example with your actual vault directory.
4. Grant local_files, run Health check, then Enable.
5. Use the Obsidian Knowledge Vault panel to list or search Markdown notes.

The adapter is read-only and rejects paths outside the allowed roots, path traversal and notes larger than 256 KiB.


## Local AI — Qwen 2.5 on the M34

The M34 local intelligence path uses a local `llama.cpp` server and the `model-router` plugin. ULTRON talks to the server only over loopback at `127.0.0.1:8080`; prompts are not forwarded to a cloud provider by this adapter.

Recommended first model: **Qwen2.5-1.5B-Instruct, Q4_K_M GGUF**. It is a practical starting point for a 4GB Android device, but Android itself consumes RAM and performance depends on the tablet's actual chipset and thermal limits. If memory pressure or slow generation occurs, use the smaller **Qwen2.5-0.5B-Instruct, Q4_K_M** instead. Do not start multiple models at once. Model weights are downloaded separately and are not stored in Git.

In Termux, after installing the ULTRON repository:

```bash
bash scripts/m34-local-ai-install.sh
```

This builds llama.cpp with a single build job and downloads the 1.5B quantized model. To choose the smaller model:

```bash
ULTRON_QWEN_SIZE=0.5B bash scripts/m34-local-ai-install.sh
```

Start the model in a dedicated Termux session:

```bash
bash scripts/m34-local-ai-start.sh
```

Leave that session running. In a second Termux session, start the ULTRON dashboard:

```bash
cd ~/ultron-plus
python -m ultron_plus.m34_server
```

Open `http://127.0.0.1:8765`, find **Model Router** in Plugin Manager, grant its declared `local_read` permission, run Health check, then Enable. The Qwen chat panel will then use the local model. If the health check fails, verify that the llama.cpp session is running on port 8080.

The local AI adapter refuses non-loopback endpoints, bounds prompts and generation, and has no cloud fallback. The initial integration is text chat only; tool execution, autonomous agents, voice, vision and retrieval-augmented generation are not yet connected to Qwen. Keep the tablet ventilated and stop the model if Android reports low memory.


## ULTRON AI — central assistant layer

The dashboard's Qwen panel is now presented as **ULTRON AI**, the system's central conversational interface. It uses an original, calm and strategic assistant persona, a local SQLite conversation history, and a bounded recent-turn context window sent to the local Qwen model. Conversation history survives dashboard restarts and can be cleared from the interface.

This is not unrestricted autonomous control. ULTRON AI can reason, explain and prepare plans; real tool execution, account access, external communication, purchases, destructive actions and device control remain gated by connected capabilities, permissions and Creator approval. The current implementation is text chat and persistent conversation memory. Voice input/output, live sensors, visual perception, broad tool orchestration and autonomous mission execution are future integrations, not current features.

 
## ULTRON AI — controlled local tool runtime

The M34 server now exposes a small allow-listed tool runtime. It is deliberately separate from free-form model output: the local model cannot invent Python, shell commands, URLs or plugin code and have them executed.

Registered tools:
- `system.status`: read local profile and audit-chain status.
- `missions.list`: read up to 20 recent local missions.
- `missions.create`: create a local mission record only after a Creator approves the exact tool request.

The tool registry is explicit; unknown tool names are rejected. Read-only tools accept no arguments. Mission creation validates a bounded goal, records a one-shot approval request and does not create the mission until approval. Approval binds to the exact tool ID and argument hash, is one-use, and is written to the audit ledger. Rejection leaves the mission store unchanged.

Local API:
- `GET /api/tools` — list registered tools and approval requirements.
- `POST /api/tools/{tool_id}/invoke` — invoke a registered tool using JSON such as `{"arguments":{}}`.
- `GET /api/tool-approvals` — list pending tool approvals.
- `POST /api/tool-approvals/{id}/resolve` — approve or reject a pending exact-action request using `{"approve":true}` or `{"approve":false}`.

This is the first controlled tool-execution foundation, not yet autonomous LLM tool-calling. The Qwen chat endpoint still returns conversational text; the model is not permitted to dispatch tools directly. A future integration can add a constrained tool-call planner that proposes one of these registered tools, while preserving this approval boundary. No shell, arbitrary Python, network, account, messaging, purchase or device-control tool is registered.

## ULTRON AI guarded tool orchestration

The local Qwen assistant now receives a compact registry of host-implemented tools and can request one exact registered action. The host validates the selected tool and arguments through `ToolRuntime`; the model cannot register new tools or run arbitrary commands.

- Read-only `system.status` and `missions.list` actions may execute immediately.
- `missions.create` creates a one-use approval request. The mission is not created until the Creator approves the exact stored arguments in the ULTRON Tool Approval Inbox.
- Tool approval records and execution outcomes are written to the local audit ledger.
- Invalid JSON, unknown tool IDs and malformed arguments do not execute.
- The planner is a local model decision, not a guarantee of correct intent recognition. Review every approval request before accepting it.

This remains a small allow-listed local tool set. It does not grant shell access, general filesystem access, browser automation, messaging, payment authority, or autonomous background operation.
