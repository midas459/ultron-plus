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
