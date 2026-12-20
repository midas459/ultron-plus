# Upstream provenance and integration

- Project: Open Ultron / OpenUltron
- Repository: https://github.com/codeWithNitish01/OpenUltron
- Release/tag: 1.1.0 / `ultron-v1.1.0`
- Pinned commit: `8ee93c965993322ed755903ffefd3825f989a131`
- Upstream tree: `9e65297e29427f355086ef30a5a800519f56f02b`
- Import method: pinned Git submodule at `vendor/openultron`
- Declared license: Apache-2.0; upstream LICENSE and NOTICE remain in the submodule.

## Audit observations

The pinned upstream `pyproject.toml` declares Python `>=3.11,<3.14`, Apache-2.0, a broad core dependency set, and many optional extras for desktop, voice, inference, browser, memory and integrations. The upstream README describes voice, desktop HUD, browser automation, Telegram, Gmail/calendar integrations, model routing and local model fallback. Its NOTICE credits OpenJarvis and states that OpenUltron is independent and is not affiliated with or endorsed by the OpenJarvis authors or Stanford University.

This is a source/metadata review, not a security certification. Dependencies, scripts, credentials, browser permissions and network behavior still need deeper review before enabling features.

## Why a submodule

The upstream tree is large and contains Python, Rust, frontend code, docs and binary assets. A pinned submodule preserves the exact revision and upstream notices without copying a binary-heavy tree into ULTRON PLUS history. A clone without submodule initialization does not check out the upstream files; use `--recurse-submodules`.

## ULTRON PLUS boundary

The first Core vertical slice lives under `src/ultron_plus`. It uses only the Python standard library for local mission persistence, policy evaluation, an extractive document-summary task, artifact output and hash-chained audit events. It does not automatically execute upstream code or enable cloud providers, paid APIs, browser workers, messaging or physical devices.

## Update procedure

Review upstream release notes and commit diff; audit license, notices, dependencies and install scripts; update the submodule to a reviewed full SHA; run both test suites in isolation; record changes and modifications here.
