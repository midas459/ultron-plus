# ULTRON PLUS — Integration Strategy

## 1. Integration posture

Integrate by demonstrated capability, not hype or repository count. Prefer small adapters around proven components over embedding entire platforms. Keep ULTRON's identity, mission, policy, memory and cost controls canonical.

## 2. Candidate review queue

| Priority | Candidate | Potential role | Decision gate |
|---|---|---|---|
| P0 | OpenUltron upstream | initial assistant/agent foundation | pinned source audit, license and security review |
| P1 | browser-use | browser agent capability | compare with upstream browser; sandbox and terms review |
| P1 | Crawl4AI | permitted public-web extraction | robots/terms/rate-limit behavior and data provenance |
| P1 | Wasmtime | isolated tool runtime | threat model and operational complexity |
| P2 | LlamaIndex | document ingestion/retrieval | keep behind knowledge adapter |
| P2 | Qdrant | vector retrieval | optional service; resource and backup review |
| P2 | Hatchet OR Temporal | durable workflow execution | choose at most one; assess hosting and operational cost |
| P2 | Langfuse | tracing and evaluation | verify exact license and data redaction |
| P3 | FreeCAD | parametric CAD | plugin/dependency and distribution review |
| P3 | MuJoCo | physics simulation | benchmark worker requirements |
| P3 | ROS 2 | robotics middleware | audit package-by-package license and safety boundary |
| P3 | Meilisearch | text search | verify license and memory profile |
| P3 | Mem0 | memory ideas | compare against canonical memory service; avoid two sources of truth |
| P3 | n8n / Dify / Firecrawl | optional external platform | fair-code/AGPL or other license obligations and overlap review |

## 3. Upstream OpenUltron import checklist

Before copying or adapting:
1. Pin exact release tag and commit SHA.
2. Fetch source tree and inspect install/build scripts.
3. Read LICENSE, NOTICE, README attribution and dependency manifests.
4. Inventory transitive dependencies and their licenses.
5. Review credential storage, network calls, browser permissions and tool execution.
6. Identify code paths that could incur cost or perform external actions.
7. Create a source mapping and modification record.
8. Preserve notices and mark modified files.
9. Run tests in a disposable environment with no production secrets.
10. Commit source import separately from ULTRON-specific modifications.

Do not use a floating branch as the reproducible source reference.

## 4. Adapter contract

Every external capability should implement:
- stable capability identifier and version;
- input/output schema;
- auth requirements and secret scope;
- data classification and retention;
- price class and quota status;
- timeout, cancellation and idempotency support;
- health and availability checks;
- provenance metadata;
- explicit list of side effects.

## 5. Dependency decision record

Approve a dependency only when:
- it solves a measured requirement;
- license and notices are compatible with intended distribution;
- security posture is acceptable;
- maintenance is active enough for the risk;
- resource use fits its deployment tier;
- data can be exported and the component replaced;
- it does not duplicate an existing canonical service.

## 6. Initial architecture recommendation

Start with a modular monolith and one process boundary for risky tool execution. Keep workflow, vector database and observability systems optional until a real workload justifies them. Avoid running Temporal, Hatchet, Qdrant, Meilisearch and a full observability stack on the 4GB client.
