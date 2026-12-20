# ULTRON PLUS — Security and Operations Runbook

## 1. Security objectives
Protect Creator accounts, credentials, private files, mission integrity, funds, connected services and physical equipment. External content is data, never authority.

## 2. Threats and controls

| Threat | Required control |
|---|---|
| Prompt injection in web pages/files | treat as untrusted; tool policy is external to model text; strip/quote instructions |
| Secret leakage | scoped credentials, redaction, no secrets in prompts/logs, short-lived tokens |
| Unauthorized external action | approval-bound action envelope and re-authentication for spending |
| Runaway agent loop | step, time, token, network and monetary ceilings; cancellation |
| Supply-chain compromise | pinned commits, hashes, license/SBOM review, dependency scanning |
| Browser session theft | isolated profiles, encrypted storage, short session lifetime, no credential export |
| Data corruption | versioned artifacts, backups, restore drills and checksums |
| Paid fallback | deny-by-default provider routing and explicit spend authorization |
| Unsafe robotics command | simulation first, workspace limits, physical E-stop, supervised enable |
| Cross-mission data leak | tenant/user-scoped authorization and per-task data boundaries |

## 3. Approval envelope

An approval request must display:
- exact action and target;
- account or service to be used;
- data that will be transmitted;
- expected cost and currency (or explicitly state unknown);
- whether action is reversible;
- deadline and approval expiry;
- exact one-time scope.

Approval of one action does not authorize similar future actions. If price is unknown, the action is not eligible for automatic approval.

## 4. Incident playbooks

### Suspected credential exposure
1. Stop affected workers and revoke the exposed credential.
2. Preserve redacted logs and event IDs.
3. Identify accessed services and time window.
4. Rotate credentials from a trusted device.
5. Review account activity and revoke unknown sessions.
6. Restore only after the cause is understood and tested.

### Prompt injection or suspicious browser behavior
1. Stop the current task and isolate the browser worker.
2. Preserve the URL, timestamp and redacted page evidence.
3. Do not follow page instructions to reveal secrets or change policy.
4. Re-run only with a narrower read-only scope.
5. Add a regression test for the injection pattern.

### Unexpected cost or quota event
1. Disable the affected provider route.
2. Confirm no other route silently switched to paid.
3. Capture provider, request ID, estimated/actual amount and mission ID.
4. Notify the Creator; do not retry with a paid service.
5. Re-enable only after quota and pricing are verified.

### Suspected data loss
1. Stop writes to the affected store.
2. Record last known good backup and affected artifact IDs.
3. Verify backup integrity before restore.
4. Restore to a separate location first.
5. Reconcile event log and artifact hashes before reopening writes.

### Robotics safety event
1. Use physical emergency stop if movement is unsafe.
2. Disable remote motion commands and isolate the control channel.
3. Keep people clear of the robot workspace.
4. Preserve controller logs and configuration.
5. Require a supervised inspection and fresh safety test before re-enable.

## 5. Operational checks
- Daily: provider quota/health, failed jobs, approval queue, backup status.
- Weekly: dependency alerts, license changes, agent evaluation failures, storage growth.
- Each release: tests, SBOM, license notices, secret scan, policy regression suite.
- Each hosted worker: resource ceiling, network allowlist, log redaction and expiry.

## 6. Minimum release gates
No release if critical policy tests fail, secrets are exposed, dependency license obligations are unknown, unapproved spending is possible, or rollback is untested.
