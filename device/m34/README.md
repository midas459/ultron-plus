# ULTRON M34 GOD MODE — Android / Termux deployment

This folder contains the first, hardware-aware deployment layer for the Modio M34 tablet.

## Design rules

- Free-first: no paid API, hosted worker, subscription or model is enabled by this installer.
- Internal storage only: the working tree lives under Termux's private home directory at `$HOME/ULTRON`.
- Lightweight by default: no Docker, Kubernetes, local LLM, desktop environment or always-on daemon.
- Safe by default: scripts do not request credentials, change Android security settings, or run remote code.
- The tablet is the control plane. Heavy jobs can later be delegated to a separately approved computer or free-tier service.

## Before running

1. Install Termux from one source only: F-Droid or the official Termux GitHub releases. Do not mix APKs/plugins signed by different sources.
2. Open Termux and allow it to finish its first package setup.
3. Make sure you have a stable Wi-Fi connection; a mobile hotspot is supported too.
4. Check available storage. Do not assume a seller's "512 GB" label is all physical internal storage.
5. Run the installer below.

## Install

From the Termux prompt:

```bash
pkg update -y
pkg install -y git curl
git clone --depth 1 https://github.com/midas459/ultron-plus.git ~/ULTRON-source
cd ~/ULTRON-source
bash device/m34/bootstrap.sh
```

The bootstrap creates `$HOME/ULTRON`, installs a small set of packages, clones ULTRON PLUS into `$HOME/ULTRON/projects/ultron-plus`, creates a Python virtual environment and runs the existing standard-library test suite.

To initialize the pinned OpenUltron upstream submodule as well (larger download; optional):

```bash
ULTRON_INIT_UPSTREAM=1 bash device/m34/bootstrap.sh
```

## Hardware report

```bash
bash device/m34/doctor.sh
```

The report prints Android build properties, CPU details, RAM and real free space visible to Termux. Review it before enabling optional features.

## GitHub authentication

GitHub CLI is optional and is not required to clone or run the local core. If installed, authenticate interactively:

```bash
gh auth login
```

Never paste a personal access token into a script, issue, chat, or repository. Never commit `.env`, SSH private keys, tokens, cookies or provider credentials.

## Network and battery

- Wi-Fi and mobile hotspot both work; avoid large submodule downloads on metered data.
- Android may stop background processes. Treat Termux jobs as foreground tasks unless you have deliberately configured and tested a supported wake/foreground arrangement.
- Keep battery optimization and background restrictions unchanged initially. Do not disable device protections blindly.
- Use `tmux` for resumable interactive terminal sessions, but remember Android can still stop the Termux process.

## Current scope

This is Stage 1: reproducible Termux setup, local Core checkout, diagnostics and tests. It does not yet provide an autonomous agent swarm, browser worker, hosted compute, model routing or a full dashboard. Those are later modules and must be integrated behind explicit permissions and free-tier cost limits.
