# 153 — Shared RAG Runtime Deployability, Data Durability & Ingestion Reachability Audit (Batch 150)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 150 — runtime RAG data lifecycle and production reachability  
**Document ID:** MINDLOOM-RAG-DEPLOYABILITY-AUDIT-153  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository + deployment-blueprint audit  
**Parent documents:** 07–09, 147–152  
**Change type:** Documentation only. No application code, database, file storage, tests, dependencies, Render service, merge or deployment changed.

---

## 0. Executive result

The latest source/deployment cross-check changes the risk assessment from document 149:

**RAG retrieval code is reachable through all 25 subject engines, but the repository's Render blueprint configures a Free web service with an ephemeral filesystem and no persistent disk. The shared SQLite file is therefore not durable on the configured target.**

The source and configuration facts are:
- render.yaml declares service type web, name mindloom-api, plan free;
- no persistent disk is declared;
- no MINDLOOM_RAG_DB environment variable is declared;
- RAGKnowledgeBase defaults to data/knowledge/mindloom_rag.sqlite3;
- the repository tree contains no SQLite/DB artifact and no data/ directory;
- SourceGroundedSubjectEngine calls RAGKnowledgeBase().retrieve(), not ingest(), on the lesson retrieval path;
- no public API upload/review route was found;
- no production source call site for RAGKnowledgeBase.ingest(), PDFKnowledgeIngestion.ingest(), or UniversalKnowledgeIngestion was found in the inspected source set;
- the Python tests populate temporary SQLite databases, which proves test behavior, not production content.

Render's official documentation states that Free web services have ephemeral filesystems and lose local file changes on deploy, restart or spin-down; Free web services cannot attach persistent disks. Therefore, if the deployed service follows this repository blueprint, runtime SQLite ingestion would be lost at those lifecycle boundaries.

**Conclusion:** the current code path can query a local RAG store, but durable production ingestion is not established. The production database may be empty on each clean start unless some untracked runtime process or different deployment configuration populates it. No live Render filesystem or RAG database was inspected, so current stored content remains UNKNOWN.

---

## 1. Deployment configuration evidence

### 1.1 render.yaml

The inspected render.yaml specifies:
- service type: web;
- name: mindloom-api;
- runtime: Python;
- plan: free;
- build command: pip install -r requirements.txt;
- start command: uvicorn api.index:app --host 0.0.0.0 --port $PORT;
- health check: /api/health;
- Supabase URL and API key environment variables;
- no disk declaration;
- no background worker declaration;
- no MINDLOOM_RAG_DB setting.

The blueprint is repository configuration, not proof that the live Render service currently matches it. A dashboard override or separate service may differ.

### 1.2 Render platform constraints

Render's current official documentation states:
- Free web services have an ephemeral filesystem;
- local file changes are lost when the service redeploys, restarts or spins down;
- Free web services cannot attach persistent disks;
- Free web services spin down after 15 minutes without inbound traffic;
- Free services are intended for testing/hobby use, not production applications.

References:
- https://render.com/docs/free
- https://render.com/docs/disks
- https://render.com/docs/deploys

These platform facts apply to the Free plan. The repo blueprint explicitly selects plan: free. They do not prove the live service has not been upgraded or changed.

---

## 2. SQLite path and lifecycle

### 2.1 Default path

In src/engines/rag_knowledge_base.py:

- DEFAULT_DB = Path(os.getenv("MINDLOOM_RAG_DB", "data/knowledge/mindloom_rag.sqlite3"))
- RAGKnowledgeBase.__init__ creates the parent directory.
- _initialize() creates documents, chunks and FTS5 tables/triggers if missing.
- no persistent volume or object-store adapter exists in this class.

Because render.yaml does not set MINDLOOM_RAG_DB and no data/knowledge/mindloom_rag.sqlite3 file is committed, a clean runtime uses the relative fallback path under its working directory.

### 2.2 Per-request initialization

SourceGroundedSubjectEngine._search_knowledge() imports RAGKnowledgeBase inside the method and calls:

RAGKnowledgeBase().retrieve(query, self.subject_id, limit=20)

The constructor creates the directory, opens SQLite, configures WAL/busy_timeout, and runs _initialize() before retrieve(). This means the request path performs local database initialization/open work rather than using a process-wide managed store handle.

This has three implications:
1. A clean instance can create an empty local database simply because a learner asks a conceptual question.
2. Every retrieval constructs a new store object and runs initialization logic; no long-lived connection/pool or explicit shared storage lifecycle is defined.
3. Multiple service instances, if later deployed, would each have their own local filesystem and SQLite database. The current Free blueprint is single-instance, but future scale-out would not create a shared database automatically.

Do not confuse SQLite's local WAL mode with cross-instance shared persistence.

---

## 3. Production ingestion reachability audit

### 3.1 Available ingestion methods

The repository contains:
- RAGKnowledgeBase.ingest(filename, payload, subject, title);
- RAGKnowledgeBase.review_document(document_id, approved, reviewer, rationale);
- SourceGroundedSubjectEngine.ingest_source_passages(passages);
- SourceGroundedSubjectEngine.ingest_document_result(ingestion_result);
- SourceGroundedSubjectEngine.review_passage(...);
- PDFKnowledgeIngestion.extract(...);
- UniversalKnowledgeIngestion ingestion methods for local repository knowledge files.

These are class methods/utilities. Their existence does not establish a production API or worker workflow.

### 3.2 Call-site findings

The inspected production call sites show:
- SourceGroundedSubjectEngine._search_knowledge calls RAGKnowledgeBase().retrieve();
- rag_reasoning.py wraps RAGKnowledgeBase.retrieve();
- no API route in api/index.py exposes RAG upload, document review, passage ingestion or registry review;
- no production source caller of RAGKnowledgeBase.ingest() was found in the inspected set;
- PDFKnowledgeIngestion is present as a class and has tests, but no production route/import caller was found;
- UniversalKnowledgeIngestion is present as a local knowledge-directory utility and has tests, but no learner upload route was found.

Tests/test_rag_knowledge_base.py explicitly creates temporary SQLite databases and calls ingest()/review_document(). It also tests that a subject engine can read from a shared test database after the test inserts and approves a document. That fixture does not populate Render production storage.

### 3.3 In-memory subject passage store

SourceGroundedSubjectEngine also has an in-memory passage dictionary:
- ingestion is bounded per call to 1,000 passages;
- each passage text is capped at 200,000 characters;
- review_passage defaults to deny if reviewer_authorizer is None;
- the default GlobalCore construction does not inject a reviewer authorizer;
- in-memory passages do not persist across process restarts.

This path is not a durable substitute for the canonical registry.

### 3.4 Evidence classification

| Question | Evidence state |
|---|---|
| Is RAG retrieval code present? | YES |
| Is retrieval reachable from subject lesson flow? | YES, via shared SourceGroundedSubjectEngine handler |
| Do all 25 engines inherit the shared retrieval handler? | YES, source imports/classes inspected |
| Does QuestionRouter expose domain_query for all 25? | YES |
| Is a public RAG upload route present? | NOT FOUND |
| Is a public RAG review route present? | NOT FOUND |
| Is a production ingest call site present in inspected code? | NOT FOUND |
| Is a SQLite database file committed? | NO |
| Is data/knowledge/mindloom_rag.sqlite3 committed? | NO |
| Does render.yaml configure a persistent disk? | NO |
| Does render.yaml specify plan: free? | YES |
| Is the live Render plan confirmed? | NO |
| Is the live RAG database inspected? | NO |
| Are current production RAG records known? | UNKNOWN |

---

## 4. 25-engine retrieval route

All 25 dedicated subject engines inherit SourceGroundedSubjectEngine. That base declares:
- domain_query with loader=self._search_knowledge;
- knowledge_search with loader=self._search_knowledge.

QuestionRouter declares domain_query for every subject. The separate knowledge_search route label is declared for 22 subjects, but the three omissions (Mathematics, Physics and Chemistry) do not remove retrieval because domain_query uses the same handler.

Thus, any subject route that executes domain_query can query the shared local RAG database. The result can include reviewed chunk text and citations. The lesson generation context formatter accepts validated execution results up to 6,000 serialized characters; oversized context is rejected as a whole rather than truncated.

Important distinction:
- retrieval route is reachable;
- persistent source data is not established;
- current production RAG contents are unknown;
- no rights-cleared curriculum source corpus is established.

---

## 5. Architectural consequences

### 5.1 Do not invest in local SQLite durability on the Free Render web service

A persistent disk is unavailable on Render Free. Adding a paid persistent disk would change the user's cost constraint and still be single-instance only. It would also couple retrieval durability to one API instance.

For the user's $0 target, do not try to turn a local SQLite file into a distributed shared knowledge store.

### 5.2 Separate source registry from RAG index

The canonical registry proposed in documents 147–152 should own:
- source identity and exact blob hash;
- edition/page/span provenance;
- claim/term/unit evidence;
- operation-specific rights;
- reviewer identity and append-only decisions.

The RAG index should be a derived retrieval projection. If the selected Supabase plan and Storage quotas are sufficient, Postgres can own metadata and a private object store can hold source bytes; the RAG retrieval index can be a rebuildable projection. Exact cost/quota feasibility requires inspecting the connected Supabase plan and usage before choosing a storage strategy.

### 5.3 Keep personal learner uploads separate

The existing shared SQLite store has no tenant_id/owner_id field. It is not suitable for private learner uploads. Personal uploads need user-scoped object storage and per-user RLS/retention/deletion; shared official curriculum sources need a separate centrally curated registry and rights workflow.

### 5.4 Avoid unnecessary RAG reimplementation

Do not create a second retrieval engine merely because the current SQLite store is ephemeral. Preserve the useful retrieval adapter concept, but change the persistence/index implementation only after:
- live Supabase schema and Storage inspection;
- rights operation decisions;
- registry schema approval;
- cost/quota review;
- target runtime and benchmark evidence.

---

## 6. Recommended next sequence

1. Read-only verify the live Render service plan, branch/commit, environment variable names (never values), disk configuration and service count.
2. If permitted, inspect only RAG database metadata from the live service; do not dump content.
3. Confirm whether the live service follows render.yaml or has dashboard overrides.
4. Verify whether any other process/job writes to RAGKnowledgeBase or the in-memory passage store.
5. Inspect the live Supabase plan, database size, Storage buckets, policies and quota usage.
6. Choose a durable $0-compatible metadata/blob/index architecture based on measured quota and operational constraints.
7. Implement only after the user explicitly approves the migration and storage design.

No live Render service was inspected or changed in this audit. The connected Render workspace previously identified in this conversation is not the MindLoom deployment workspace; no attempt was made to inspect or mutate it.

---

## 7. Immediate release decision

- Do not claim the current RAG database is durable on the Render Free blueprint.
- Do not claim the production RAG database is populated or empty without inspecting the live instance.
- Do not claim uploaded learner documents survive a deploy/restart/spin-down.
- Do not treat the current SQLite approved state as official curriculum verification.
- Do not add a persistent disk to Render Free; the platform does not support it.
- Do not build a new RAG service before the live Supabase/storage and rights review.
- Keep RAG retrieval as an optional/guarded capability and preserve deterministic engine calculations independently.

---

## 8. References

### Repository
- [render.yaml](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/render.yaml)
- [RAGKnowledgeBase](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/rag_knowledge_base.py)
- [SourceGroundedSubjectEngine](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/source_grounded_subject_engine.py)
- [QuestionRouter](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/question_router.py)
- [API](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)
- [RAG tests](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_rag_knowledge_base.py)

### Render official documentation
- Free services: https://render.com/docs/free
- Persistent disks: https://render.com/docs/disks
- Deploys and ephemeral filesystem: https://render.com/docs/deploys

**Final status:** IN_RESEARCH / DRAFT. The configured Render Free blueprint is incompatible with durable local SQLite RAG storage. Retrieval code is reachable, but a durable production ingestion/data source has not been established. Live service state remains unknown. No code, database, tests, dependencies, Render service, merge or deployment changed.
