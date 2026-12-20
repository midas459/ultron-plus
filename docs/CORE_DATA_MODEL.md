# ULTRON PLUS — Core Data Model

**Purpose:** conceptual schema for implementation. IDs and fields are proposals, not an existing database migration.

## Core entities

### Creator
- `creator_id`: stable internal identity
- `auth_subject`: external identity-provider subject (never use email as primary key)
- `created_at`, `status`, `security_level`

### Mission
- `mission_id`, `creator_id`, `goal`, `status`
- `constraints`, `acceptance_criteria`, `created_at`, `updated_at`
- `parent_mission_id` for explicitly linked missions

### Task
- `task_id`, `mission_id`, `owner_agent_id`, `depends_on[]`
- `input_ref`, `output_ref`, `status`, `retry_count`
- `resource_limit`, `deadline`, `verification_state`

### Approval
- `approval_id`, `mission_id`, `task_id`, `action_hash`
- `action_summary`, `target`, `data_disclosure`, `cost_estimate`
- `decision`, `approved_by`, `expires_at`, `consumed_at`

Approval is bound to a canonical hash of the exact action payload. Any material change invalidates it.

### Provider
- `provider_id`, `capabilities[]`, `region`, `price_class`
- `quota_status`, `health_status`, `last_checked_at`
- `terms_url`, `data_policy_ref`

Unknown price or quota is not equivalent to free or available.

### Artifact
- `artifact_id`, `mission_id`, `kind`, `content_ref`, `content_hash`
- `created_by`, `created_at`, `version`, `classification`
- `source_refs[]`, `parent_artifact_ids[]`

### Source
- `source_id`, `uri`, `publisher`, `retrieved_at`
- `published_at`, `content_hash`, `license_or_terms`
- `confidence`, `verification_status`

### AuditEvent
- `event_id`, `correlation_id`, `creator_id`, `mission_id`
- `event_type`, `actor`, `policy_decision`, `timestamp`
- `redacted_payload`, `previous_event_hash`, `event_hash`

## Data classification
- **Public:** public information intended for broad distribution.
- **Internal:** operational metadata and non-public product configuration.
- **Confidential:** user files, private messages, credentials metadata and sensitive business information.
- **Restricted:** secrets, authentication tokens, recovery codes and highly sensitive records.

Secrets should not be stored as ordinary artifact content. Use a dedicated secret manager or encrypted credential store with narrow access.

## Storage rules
- One canonical memory service; derived indexes are rebuildable.
- Store references and hashes for large artifacts; avoid duplicating file bytes across services.
- Encrypt in transit and at rest where supported.
- Apply retention and deletion policy to source files, derived embeddings, caches and backups.
- Never train or share user data with a provider unless explicitly authorized and disclosed.
- Keep audit records tamper-evident and redact sensitive payloads.
