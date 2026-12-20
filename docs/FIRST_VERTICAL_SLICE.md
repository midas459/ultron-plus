# First working ULTRON PLUS vertical slice

## Implemented in this commit

- Python 3.11+ package with no runtime dependencies.
- SQLite-backed mission state.
- Conservative local policy decisions.
- Local extractive document-summary task (not an LLM).
- Artifact output with SHA-256 digest in the audit event.
- Hash-chained audit events and integrity verification.
- CLI for mission creation, summary execution, inspection and audit.
- Unit tests for policy gates and mission completion/failure.

## Not implemented

No LLM inference, voice, browser, Telegram, Gmail/calendar, web API, multi-user authentication, cloud workers, provider routing, purchasing, external messaging, CAD, simulation or robotics actuation.

## Run

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m unittest discover -s tests -v
echo "ULTRON PLUS is a local-first mission system. This sample document describes a safe task." > sample.txt
ultron-plus create "Summarize the sample document"
# Copy the returned mission ID:
ultron-plus summarize MISSION_ID --file sample.txt
ultron-plus show MISSION_ID
ultron-plus audit
```

The default state directory is `.ultron-plus/`. The audit chain detects accidental edits but is not a defense against an attacker who can rewrite the database and recompute every hash. Do not put secrets in mission goals or input documents.
