# ULTRON PLUS M34 — Complete Foundation

**WELCOME, CREATOR.**

This repository is the canonical ULTRON PLUS project. The M34 build is a lightweight Android/Termux deployment profile over the existing Python Core. It is not a replacement Android operating system.

## M34 first setup

Install Termux from F-Droid, then in Termux:

```bash
pkg update -y && pkg upgrade -y
pkg install -y python git
git clone --recurse-submodules https://github.com/midas459/ultron-plus.git
cd ultron-plus
python -m pip install -e .
python -m unittest discover -s tests -v
python -m ultron_plus.plugins list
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

The existing SQLite mission Core remains the foundation. This change adds a validated 100-entry plugin specification catalog and a read-only catalog CLI. It does not claim all 100 plugins, Obsidian/Notion connectors, browser agents, CAD, simulation or robotics are already implemented. Those require adapters, credentials or host software, compatibility checks and tests.

## Workspace extensions

Obsidian and Notion are tracked as two additional workspace extensions alongside the 100 numbered master-directory plugins. Obsidian is intended for local-first knowledge-vault access; Notion is an optional network connector. Both remain specified, not implemented, and require permission/health checks before activation.

## Plugin Manager operations

The M34 dashboard includes persistent plugin metadata, configuration, permission grants/revocation, health checks, enable/disable controls and a pending approval inbox. Runtime state is stored in the local plugins.sqlite3 database beside the Core database.

The lifecycle is default-deny:
- A plugin starts disabled.
- Grant only permissions declared by its manifest.
- Configuration accepts bounded scalar settings and rejects secret-like keys. Store credentials in protected environment settings, never in the plugin database or Git.
- Health checks report adapter_missing until a reviewed adapter is registered.
- Enablement is refused without an adapter and all declared permission grants.
- Plugins requiring network or external-account access create an approval request.
- Revoking a required permission disables the plugin.
- Approval resolution rechecks adapter availability and permissions.

Current M34 release registers no third-party adapters. This is intentional: the manager is operational, while the 102 catalogue entries remain inactive specifications until their real adapters are implemented and tested.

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

## First local adapters

Two reviewed local adapters are registered by the M34 server:

- SQLite: checks the existing Core database using SQLite quick_check. It can be health-checked and enabled after granting its declared local_read permission.
- Obsidian: read-only Markdown vault adapter. Configure the vault path in Plugin Manager, grant local_files, run health check, then enable. The path must be inside Termux home or Termux shared storage. The connector supports listing notes, reading an individual Markdown note and searching note text. It does not create or modify notes.

The Obsidian connector is local-only and performs no network requests. No Notion, Supabase, AI-provider, browser automation, CAD, physics or robotics adapters are registered in this M34 release.
