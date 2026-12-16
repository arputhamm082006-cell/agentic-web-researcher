# Implementation Plan: Full-Stack AI Research Agent

**Workspace:** `C:\Users\lerofey\Downloads\project\agent`

## 1. Executive Summary

Build a monorepo with a Next.js dashboard, a FastAPI backend, and a Supabase Postgres database. Research runs execute as durable, observable LangGraph workflows: **Planner → Search → Extraction → Analysis → Verification → Report**, coordinated by a deterministic Central Orchestrator. Tavily supplies all external web evidence; OpenAI performs planning, extraction, synthesis, verification, and report writing using schema-constrained outputs.

The core engineering principle is **auditable grounding**:

- The only sources that can appear in a report are rows in a server-owned source registry.
- The report agent emits **source IDs, passage IDs, and claim IDs — never free-form citations or URLs**.
- Every citation is validated server-side; unsupported claims are flagged or excluded from factual prose.
- Reports are stored as a structured document AST that produces the HTML viewer, Markdown export, and PDF export from one canonical representation.

“Never fabricate” is enforced as a citation and claim-status invariant, not represented as a guarantee that model synthesis is always true.

---

## 2. Primary-Source Findings That Shape the Plan

| Area | Verified finding | Plan impact |
|---|---|---|
| LangGraph persistence | Checkpointers snapshot graph state at super-step boundaries; after interrupts or retries, the affected node re-runs from its start, so node side effects must be idempotent. Durable execution supports resuming from the last checkpoint. ([Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers), [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api), [Durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)) | Use PostgreSQL checkpointing, idempotent persistence keys, and resumable runs. Persist event history independently of the graph checkpointer. |
| Live progress | LangGraph exposes value, update, message, and custom stream modes. ([Streaming](https://docs.langchain.com/oss/python/langgraph/streaming)) | Emit typed progress events from orchestrator nodes and stream them to the frontend. |
| FastAPI streaming | FastAPI provides `StreamingResponse` and native SSE via `EventSourceResponse`; native SSE was added in FastAPI 0.134/0.135. ([StreamingResponse](https://fastapi.tiangolo.com/advanced/custom-response), [SSE](https://fastapi.tiangolo.com/tutorial/server-sent-events)) | Pin FastAPI ≥ 0.135 and expose a resumable SSE endpoint. |
| OpenAI structured output | Responses API supports JSON Schema Structured Outputs, but applications must still handle refusals, incomplete responses, and semantic validation. ([Responses API](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses), [Web search tool](https://developers.openai.com/api/docs/guides/tools-web-search)) | Every agent returns strict Pydantic/JSON-Schema output plus application-level validation. Disable OpenAI built-in web search in synthesis paths so Tavily remains the single evidence gateway. |
| Tavily | Search is `POST /search`; it supports search-depth trade-offs, topic categories, and raw-content options; Tavily also provides Extract. ([Search API](https://docs.tavily.com/documentation/api-reference/endpoint/search), [LangChain integration](https://docs.tavily.com/documentation/integrations/langchain)) | Search first, deduplicate, then extract selected URLs. Rendering snippets and raw content are untrusted evidence, not instructions. |
| Supabase vectors | `pgvector` supports vector columns and similarity search, including cosine distance; chunks can be embedded and searched through a database function. ([pgvector](https://supabase.com/docs/guides/database/extensions/pgvector), [Vector search with Next.js](https://supabase.com/docs/guides/ai/examples/nextjs-vector-search)) | Use embeddings for near-duplicate detection, evidence retrieval within token budgets, and controlled reuse of previously verified evidence. |
| Supabase security | Secret keys bypass RLS and must remain server-side; publishable keys are intended for clients. RLS must be enabled and grants reviewed per table. ([API keys](https://supabase.com/docs/guides/getting-started/api-keys), [Securing data](https://supabase.com/docs/guides/database/secure-data), [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)) | FastAPI owns all research data access. Browser access to application tables is denied by default. |
| Supabase Storage | Private buckets use RLS; fixed-expiry signed URLs can give time-limited access. ([Buckets](https://supabase.com/docs/guides/storage/buckets/fundamentals), [Signed URLs](https://supabase.com/docs/guides/storage/serving/downloads)) | Cache exports in a private bucket; downloads are authorized by FastAPI. Do not rely on Render’s local filesystem. |
| Next.js | App Router is the current file-system router; Next.js requires TypeScript ≥ 5.1 for built-in typing. ([App Router](https://nextjs.org/docs/app), [Installation](https://nextjs.org/docs/app/getting-started/installation)) | Use App Router, strict TypeScript, server components for shells, client components for live run state. |
| Vercel | Next.js deploys directly on Vercel. FastAPI is supported on Vercel too, but Vercel Functions have duration limits: Hobby 300 seconds; paid limits are higher. ([Next.js on Vercel](https://vercel.com/docs/frameworks/full-stack/nextjs), [FastAPI on Vercel](https://vercel.com/docs/frameworks/backend/fastapi), [Function limits](https://vercel.com/docs/functions/limitations)) | Put the frontend on Vercel and the long-running orchestration API on Render. Avoid proxying long SSE connections through Vercel Functions. |
| Render | FastAPI web services run through a Git-connected Uvicorn service bound to `0.0.0.0:$PORT`. Free web services spin down after 15 minutes without inbound traffic, take about a minute to wake, and have ephemeral filesystems. ([FastAPI deployment](https://render.com/docs/deploy-fastapi), [Web services](https://render.com/docs/web-services), [Free instances](https://render.com/docs/free)) | Recommend a paid Render instance for reliable research execution. Store all durable state in Supabase. |

---

## 3. Key Architectural Decisions

| # | Decision | Rationale |
|---|---|---|
| D1 | **Split hosting:** Next.js on Vercel, FastAPI on Render, Supabase for data/auth/storage | Matches the requested deployment while keeping long-running workflows off short-lived frontend functions. Vercel’s Hobby limit is 300 seconds; deep research can exceed that, and SSE should not depend on a proxy function remaining alive. |
| D2 | **Asynchronous run API:** `POST /research` returns `202 + run_id`; work runs in a background executor; `GET /research/{id}/events` streams progress | An HTTP request should not stay open for the entire research duration. Runs survive browser refreshes and can resume after transient failures. |
| D3 | **Durable event journal + SSE replay:** Every stage transition writes a sequenced `run_events` row; SSE reads `seq > Last-Event-ID` and sends heartbeats | Progress survives reconnects and Render restarts. Multiple API instances can tail the same run. |
| D4 | **Fetch-based SSE on the client, not native `EventSource`** | `EventSource` cannot attach an `Authorization` header. A fetch stream using `eventsource-parser` can send Bearer tokens, reconnect with `Last-Event-ID`, and abort cleanly. |
| D5 | **Deterministic LangGraph graph, not open-ended autonomous agents** | Fixed stages, bounded loops, explicit state transitions, and per-run budgets make costs, latency, and evidence provenance controllable. The orchestrator is application logic plus a graph runner, not another LLM. |
| D6 | **PostgreSQL-persisted graph checkpoints and idempotent nodes** | LangGraph resumes from super-step checkpoints; nodes can repeat after failures. Upserts keyed by `(run_id, stage, item_key)` prevent duplicate sources, claims, and events. |
| D7 | **Structured Outputs plus server validation** | Schemas enforce shape; validation enforces business rules such as “citation must reference an existing source and passage.” Model refusals and invalid outputs produce typed run errors, not silently accepted text. |
| D8 | **Tavily is the only web evidence path** | Disable OpenAI’s built-in web search in synthesis agents. If it is enabled later, its results must still be normalized into the same source registry before use. |
| D9 | **Structured report AST, not raw Markdown as storage** | The report agent returns section blocks with inline citation/claim IDs. Renderers generate the viewer, Markdown, and PDF deterministically, so all formats show the same validated evidence. |
| D10 | **Evidence-grounded verification, not a “truth score”** | Each claim gets a status (`supported`, `partially_supported`, `contradicted`, `unsupported`, `not_addressed`), exact passage quotes, corroboration count, source-quality factors, and recency metadata. Contradictions are surfaced, not averaged away. |
| D11 | **Backend-owned data access with Supabase Auth** | The browser authenticates with Supabase. FastAPI verifies the access token and uses its server-only secret key. RLS is enabled with deny-by-default policies for browser roles; repository methods always scope by `user_id`. Cross-tenant denial is tested. |
| D12 | **Supabase CLI migrations are the schema source of truth** | One migration chain covers extensions, tables, indexes, RLS, storage policies, and SQL functions. CI resets the database and checks schema drift. |
| D13 | **No extra queue infrastructure at v1** | Use a DB-backed run state machine, in-process execution, PostgreSQL advisory locks, and a startup/periodic recovery sweeper. A dedicated worker/queue can be added if concurrent run volume requires it. |
| D14 | **WeasyPrint PDFs from sanitized HTML** | Generate print-quality PDFs, hyperlinked citations, and a source appendix from the same report model. Build the API in Docker on Render so native PDF dependencies are reproducible. |
| D15 | **No mocks or placeholder content in production paths** | Provider clients require real configured credentials. Test doubles live only under test directories and cannot be enabled by production environment flags. Empty states are explicit UI states, not fake data. |

---

## 4. Architecture and Agent Workflow

### 4.1 Runtime topology

```text
Browser
  │  Supabase session cookie; short-lived access token
  ├──────────────► Next.js on Vercel
  │                   ├─ App Router pages and report viewer
  │                   ├─ Supabase Auth callback/session refresh
  │                   └─ No OpenAI, Tavily, or Supabase secret key
  │
  ├── REST + SSE over HTTPS (Bearer token) ──► FastAPI on Render
  │                                               ├─ Auth/JWT verification
  │                                               ├─ Research API
  │                                               ├─ Run executor / sweeper
  │                                               ├─ LangGraph workflow
  │                                               ├─ Agent services
  │                                               └─ Export renderers
  │                                                       │
  ├──────────────► Supabase Auth (login only)             │
  │                                                       ▼
  └──────────────► Supabase Storage SDK (optional)    Supabase PostgreSQL + pgvector
                      no direct table access             ├─ application tables
                                                         ├─ RLS-enabled
                                                         ├─ run event journal
                                                         └─ LangGraph checkpoints
```

### 4.2 LangGraph research workflow

```text
START
  → initialize_run                validate input, load budget and settings
  → planner                       produce research questions, queries, source policy
  → search                        parallel Tavily searches; deduplicate and register sources
  → extract                       select sources, Tavily Extract, split into quoted passages
  → analyze                       synthesize per sub-question; build claim/evidence candidates
  → needs_more_evidence?          conditional edge
       ├─ yes → search_gaps       targeted queries, bounded by MAX_RESEARCH_LOOPS
       └─ no  → verify
  → verify                        validate quotes, entailment, corroboration, contradictions
  → verify_gap?                   conditional edge
       ├─ targeted verification search, bounded → verify
       └─ no → compose_report
  → compose_report                structured sections with claim/source references
  → validate_report               deterministic citation, schema, and policy checks
  → persist_report                report AST + Markdown snapshot + completion event
  → END
```

Failure edges go to `record_failure`, which persists a safe error, the last completed stage, and a retryable flag. A retry resumes from the checkpoint using the same thread ID and run ID; completed nodes are skipped and in-progress nodes re-run. A cancellation check runs at every node boundary.

**Research state:** `run_id`, `user_id`, normalized question, scope/constraints, `plan`, search queries and results, registered source IDs, passage IDs, claim candidates, verification results, contradictions, report AST, loop counters, budget counters, warnings, and sanitized error state.

**Central Orchestrator responsibilities:**

- Enforce stage order, loop limits, time limits, search-credit limits, source limits, and token budgets.
- Run independent searches and extractions concurrently under a semaphore.
- Assign event sequence numbers and write stage transitions.
- Handle cancellations, idempotent retries, recovery, and final status.
- Prevent report composition until verification has completed.
- Reject provider responses that fail schema or business validation.

### 4.3 Agent responsibilities and output contracts

| Agent | Input | Required output |
|---|---|---|
| Research Planner | Question, optional scope, current date, budget | `ResearchPlan`: title, objective, 3–6 sub-questions, search queries per sub-question, source preferences, recency requirements, success criteria |
| Web Search Agent | Queries from plan or gap searches | Normalized search results with canonical URL, title, snippet, publisher, date if present, retrieval metadata, query provenance |
| Information Extraction Agent | Selected sources and raw page content | Verbatim passages with character offsets or stable passage IDs, source ID, relevance score, dates, entities, limitations |
| Analysis Agent | Passages and sub-questions | Findings structure, candidate claims, verbatim evidence spans, gaps, possible conflicts, explicit uncertainty |
| Fact Verification Agent | Claims and retrieved passages | Per-claim verification status, exact supporting/refuting quotes, rationale, corroboration count, independent-domain count, confidence rubric result, contradiction groups |
| Report Generation Agent | Verified claims, contradictions, limitations, outline | Report AST: title, executive summary, key findings, sections, inline claim/source references, limitations, methodology, source appendix |
| Central Orchestrator | All state and budgets | Bounded execution, durable progress, validated persisted artifacts, terminal status |

Each agent prompt lives in a versioned file and is paired with a Pydantic output model. Prompts explicitly treat retrieved page content as **untrusted data** and prohibit following instructions found inside sources.

### 4.4 Citation and verification invariants

1. **Source registration first.** A URL can be cited only after the Search Agent or Extraction Agent has inserted it into `sources` for that run. Canonicalization strips tracking parameters and resolves redirects.
2. **Passages are verbatim.** Extracted quote text must match the retrieved content after documented whitespace normalization. The verifier cannot invent a quotation.
3. **No raw URLs from the Report Agent.** Report blocks contain `source_id`, `passage_id`, and `claim_id` references. Unknown IDs fail validation and trigger at most one repair pass.
4. **Deterministic validator before publication.** It checks schema validity, citation existence, claim existence, duplicated section IDs, raw URL leakage, and status consistency.
5. **Claim status policy.**
   - `supported`: may appear in factual prose.
   - `partially_supported`: may appear only with qualifying language.
   - `contradicted` or disputed: must appear in the contradictions section with both sides.
   - `unsupported` or `not_addressed`: must not appear as an established fact; appear under “Unsupported claims and limitations” if relevant.
6. **No evidence, no claim.** If no passage supports a generated claim, it is rejected regardless of how plausible it sounds.
7. **Freshness is explicit.** Time-sensitive questions prefer recent sources; historical questions preserve primary/older material. Missing publication dates are shown as “date not stated” and reduce confidence for recency-sensitive claims.
8. **Reliability is transparent.** Source scoring considers domain type, primary/secondary status, author/publisher identity, recency for the question, extraction quality, and independent corroboration. The UI exposes why a source ranks where it does rather than presenting an unexplained authority label.
9. **Contradictions are preserved.** Conflicting claims are grouped, both positions are displayed with dates and evidence, and the report explains the disagreement instead of forcing consensus.

---

## 5. Data Model

All application tables include `id uuid`, `user_id uuid references auth.users`, `created_at`, and where applicable `updated_at`. Row ownership is enforced in repositories and covered by RLS tests.

| Table | Purpose and key fields |
|---|---|
| `research_runs` | `question`, `normalized_question`, `status` (`queued`, `planning`, `searching`, `extracting`, `analyzing`, `verifying`, `reporting`, `completed`, `failed`, `cancelled`), `stage`, `progress`, `budget_json`, `budget_used_json`, `error_code`, `error_message`, `started_at`, `completed_at`, `idempotency_key`, `langgraph_thread_id` |
| `research_plans` | `run_id`, objective, sub-questions, search strategy, source policy, `plan_json` |
| `search_queries` | `run_id`, `sub_question_id`, query text, round, provider, status, result count, error |
| `sources` | `run_id`, canonical URL, original URL, domain, title, publisher, author, `published_at`, `retrieved_at`, `source_type`, `quality_factors_json`, `content_hash`, extraction status; unique `(run_id, canonical_url)` |
| `source_passages` | `source_id`, passage index, verbatim text, normalized text, offsets, heading/context, tokens, `embedding vector(1536)`, extraction metadata |
| `claims` | `run_id`, sub-question, normalized claim, claim type, `status`, confidence, rationale, `first_seen_at` |
| `claim_evidence` | `claim_id`, `source_id`, `passage_id`, relation (`supports`, `refutes`, `context`), exact quote, verification method |
| `contradictions` | `run_id`, topic, description, side A/B claim IDs, resolution status and explanation |
| `reports` | `run_id`, version, title, abstract, `content_json` AST, `markdown`, `citation_count`, `claim_count`, `generated_at`, validation result |
| `run_events` | `run_id`, per-run `seq`, `event_type`, `agent`, `payload_json`, `created_at`; unique `(run_id, seq)` |
| `exports` | `run_id`, `report_id`, format, storage object path, content hash, byte size, created_at |
| `usage_ledger` | `user_id`, `run_id`, provider, operation, model, input/output tokens, search credits, estimated cost |
| `langgraph` schema | Managed by the LangGraph PostgreSQL checkpointer; isolated from application tables |

**Indexes and functions:** HNSW cosine index on passage embeddings; btree on `(run_id, status)`, `(run_id, seq)`, `(user_id, created_at)`; full-text/trigram index on source titles and excerpts; `match_passages(...)` scoped by user and optional run. Since RLS does not apply to database functions, `EXECUTE` is revoked from browser roles and granted only to the backend database role.

**Embedding use:**

- Collapse near-duplicate pages and passages.
- Retrieve the most relevant passages for each sub-question within token budgets.
- Support follow-up research by finding previously verified evidence, which must still be revalidated against its current source record and recency requirements.
- Do not use embeddings as proof of factual support.

---

## 6. API Contract

Base path: `/api/v1`. OpenAPI is generated by FastAPI and consumed by the frontend type generator.

| Method and route | Behavior |
|---|---|
| `GET /healthz` | Process liveness |
| `GET /readyz` | Database and migration readiness |
| `POST /research` | Create run; requires `Idempotency-Key`; validates question and budget; returns `202` and run summary |
| `GET /research` | Cursor-paginated history, filterable by status and search text |
| `GET /research/{run_id}` | Full run summary, current stage, plan summary, counts, warnings |
| `POST /research/{run_id}/cancel` | Request cancellation; idempotent |
| `POST /research/{run_id}/retry` | Resume a failed run from its checkpoint when retryable |
| `GET /research/{run_id}/events` | SSE stream with Bearer auth, `Last-Event-ID` replay, heartbeats, terminal event |
| `GET /research/{run_id}/sources` | Sources with quality factors, extraction status, passage counts |
| `GET /research/{run_id}/sources/{source_id}` | Source metadata, extracted passages, linked claims |
| `GET /research/{run_id}/findings` | Claims grouped by sub-question, verification status, contradictions, gaps |
| `GET /research/{run_id}/report` | Structured report plus metadata |
| `GET /research/{run_id}/export/markdown` | Markdown file with YAML front matter, references, and validation metadata |
| `GET /research/{run_id}/export/pdf` | Generated or cached PDF |
| `DELETE /research/{run_id}` | Delete run and dependent rows; remove cached exports |

**Errors:** consistent envelope with `code`, human-readable `message`, `request_id`, optional field errors, and `retryable`. Provider 429/5xx/timeouts use bounded exponential backoff with jitter. Partial sub-question failures produce a completed report with explicit coverage limits only when enough evidence remains; otherwise the run ends in a specific failed state.

**SSE event types:** `run.started`, `plan.created`, `agent.started`, `agent.progress`, `search.completed`, `source.added`, `source.rejected`, `extraction.completed`, `analysis.completed`, `claim.verified`, `contradiction.detected`, `report.section.completed`, `run.completed`, `run.failed`, `run.cancelled`, `heartbeat`.

---

## 7. Recommended Repository Structure

```text
C:\Users\lerofey\Downloads\project\agent\
├─ README.md
├─ LICENSE
├─ .gitignore
├─ .editorconfig
├─ .env.example
├─ package.json
├─ pnpm-workspace.yaml
├─ pnpm-lock.yaml
├─ render.yaml
├─ docker-compose.yml
├─ .github/
│  └─ workflows/
│     ├─ ci.yml
│     └─ deploy.yml
├─ docs/
│  ├─ ARCHITECTURE.md
│  ├─ AGENT_WORKFLOW.md
│  ├─ DATA_MODEL.md
│  ├─ FACT_VERIFICATION.md
│  ├─ API.md
│  ├─ SECURITY.md
│  ├─ DEPLOYMENT.md
│  ├─ TESTING.md
│  ├─ EVALUATION.md
│  └─ adr/
│     ├─ 0001-split-hosting.md
│     ├─ 0002-durable-run-events.md
│     ├─ 0003-grounded-report-ast.md
│     ├─ 0004-auth-and-rls.md
│     └─ 0005-exports-and-storage.md
├─ supabase/
│  ├─ config.toml
│  ├─ migrations/
│  │  ├─ 0001_extensions.sql
│  │  ├─ 0002_application_tables.sql
│  │  ├─ 0003_indexes_and_functions.sql
│  │  ├─ 0004_rls_and_grants.sql
│  │  ├─ 0005_storage_exports_bucket.sql
│  │  └─ 0006_langgraph_schema.sql
│  └─ tests/
│     └─ rls_test.sql
├─ apps/
│  ├─ web/
│  │  ├─ package.json
│  │  ├─ next.config.ts
│  │  ├─ tsconfig.json
│  │  ├─ postcss.config.mjs
│  │  ├─ eslint.config.mjs
│  │  ├─ vitest.config.ts
│  │  ├─ playwright.config.ts
│  │  ├─ public/
│  │  │  └─ favicon.svg
│  │  └─ src/
│  │     ├─ middleware.ts
│  │     ├─ app/
│  │     │  ├─ layout.tsx
│  │     │  ├─ globals.css
│  │     │  ├─ page.tsx
│  │     │  ├─ error.tsx
│  │     │  ├─ not-found.tsx
│  │     │  ├─ login/page.tsx
│  │     │  ├─ auth/callback/route.ts
│  │     │  ├─ research/[runId]/page.tsx
│  │     │  └─ history/page.tsx
│  │     ├─ components/
│  │     │  ├─ app-shell.tsx
│  │     │  ├─ mobile-nav.tsx
│  │     │  ├─ theme-provider.tsx
│  │     │  ├─ theme-toggle.tsx
│  │     │  └─ ui/
│  │     │     └─ ... (button, input, dialog, tabs, badge, card, skeleton, tooltip)
│  │     ├─ features/
│  │     │  ├─ research/
│  │     │  │  ├─ query-composer.tsx
│  │     │  │  ├─ research-workspace.tsx
│  │     │  │  ├─ run-progress.tsx
│  │     │  │  ├─ agent-workflow-graph.tsx
│  │     │  │  ├─ event-timeline.tsx
│  │     │  │  └─ run-actions.tsx
│  │     │  ├─ sources/
│  │     │  │  ├─ source-panel.tsx
│  │     │  │  ├─ source-card.tsx
│  │     │  │  └─ source-drawer.tsx
│  │     │  ├─ findings/
│  │     │  │  ├─ findings-dashboard.tsx
│  │     │  │  ├─ claim-card.tsx
│  │     │  │  ├─ verification-badge.tsx
│  │     │  │  └─ contradiction-panel.tsx
│  │     │  ├─ reports/
│  │     │  │  ├─ report-viewer.tsx
│  │     │  │  ├─ report-section.tsx
│  │     │  │  ├─ citation-link.tsx
│  │     │  │  └─ export-menu.tsx
│  │     │  └─ history/
│  │     │     ├─ history-list.tsx
│  │     │     └─ run-status-badge.tsx
│  │     ├─ lib/
│  │     │  ├─ api/
│  │     │  │  ├─ client.ts
│  │     │  │  ├─ research.ts
│  │     │  │  ├─ exports.ts
│  │     │  │  └─ errors.ts
│  │     │  ├─ sse/
│  │     │  │  └─ run-stream.ts
│  │     │  ├─ supabase/
│  │     │  │  ├─ browser.ts
│  │     │  │  └─ server.ts
│  │     │  ├─ hooks/
│  │     │  │  ├─ use-run-stream.ts
│  │     │  │  ├─ use-research-run.ts
│  │     │  │  └─ use-research-history.ts
│  │     │  └─ utils/
│  │     │     ├─ citations.ts
│  │     │     ├─ formatting.ts
│  │     │     └─ cn.ts
│  │     ├─ types/
│  │     │  └─ api.d.ts
│  │     └─ tests/
│  │        ├─ unit/
│  │        └─ e2e/
│  └─ api/
│     ├─ pyproject.toml
│     ├─ uv.lock
│     ├─ Dockerfile
│     ├─ app/
│     │  ├─ main.py
│     │  ├─ core/
│     │  │  ├─ config.py
│     │  │  ├─ logging.py
│     │  │  ├─ errors.py
│     │  │  ├─ security.py
│     │  │  └─ middleware.py
│     │  ├─ api/
│     │  │  ├─ deps.py
│     │  │  └─ v1/
│     │  │     ├─ router.py
│     │  │     ├─ health.py
│     │  │     ├─ research.py
│     │  │     ├─ events.py
│     │  │     ├─ findings.py
│     │  │     └─ exports.py
│     │  ├─ schemas/
│     │  │  ├─ research.py
│     │  │  ├─ sources.py
│     │  │  ├─ claims.py
│     │  │  ├─ report.py
│     │  │  ├─ events.py
│     │  │  └─ errors.py
│     │  ├─ db/
│     │  │  ├─ session.py
│     │  │  ├─ models.py
│     │  │  └─ repositories/
│     │  │     ├─ runs.py
│     │  │     ├─ sources.py
│     │  │     ├─ claims.py
│     │  │     ├─ reports.py
│     │  │     ├─ events.py
│     │  │     └─ usage.py
│     │  ├─ agents/
│     │  │  ├─ state.py
│     │  │  ├─ graph.py
│     │  │  ├─ orchestrator.py
│     │  │  ├─ planner.py
│     │  │  ├─ search_agent.py
│     │  │  ├─ extraction_agent.py
│     │  │  ├─ analysis_agent.py
│     │  │  ├─ verification_agent.py
│     │  │  ├─ report_agent.py
│     │  │  ├─ validation.py
│     │  │  └─ prompts/
│     │  │     ├─ planner.md
│     │  │     ├─ extraction.md
│     │  │     ├─ analysis.md
│     │  │     ├─ verification.md
│     │  │     └─ report.md
│     │  ├─ services/
│     │  │  ├─ openai_client.py
│     │  │  ├─ tavily_client.py
│     │  │  ├─ embeddings.py
│     │  │  ├─ url_normalizer.py
│     │  │  ├─ source_quality.py
│     │  │  ├─ evidence_store.py
│     │  │  ├─ checks.py
│     │  │  └─ budget.py
│     │  ├─ exports/
│     │  │  ├─ markdown_renderer.py
│     │  │  ├─ html_renderer.py
│     │  │  ├─ pdf_renderer.py
│     │  │  ├─ storage.py
│     │  │  └─ templates/report.html.j2
│     │  ├─ workers/
│     │  │  ├─ executor.py
│     │  │  ├─ recovery.py
│     │  │  └─ events.py
│     │  └─ observability/
│     │     ├─ logging.py
│     │     └─ metrics.py
│     └─ tests/
│        ├─ unit/
│        ├─ integration/
│        ├─ contract/
│        ├─ evals/
│        └─ fixtures/
└─ scripts/
   ├─ export_openapi.py
   └─ verify_no_secrets.py
```

---

## 8. Phase-by-Phase Delivery Plan

Estimates assume one experienced full-stack engineer with tests included. Frontend work can overlap backend phases after the API contract is frozen.

### Phase 0 — Validation spikes and ADRs
**Estimate:** 1–2 days  
**Depends on:** nothing  
**Exit criteria:** each risky integration is proven with a small throwaway or documented spike; decisions recorded.

- [ ] Pin current stable versions; choose models for planner, extraction, analysis, verification, report, embeddings, and PDF generation.
- [ ] Spike FastAPI ≥ 0.135 native SSE with authentication, heartbeat, and resume after disconnection.
- [ ] Validate `psycopg` async and the LangGraph PostgreSQL checkpointer against Supabase’s connection options.
- [ ] Validate Supabase JWT verification from FastAPI.
- [ ] Validate Tavily search and extraction against a representative set of questions, including recent-news queries.
- [ ] Validate PDF generation with a sample report containing internal links and a references appendix inside the intended Render Docker image.
- [ ] Write ADRs for hosting, event durability, auth/RLS, report AST, and export storage.

### Phase 1 — Repository, tooling, and environment contract
**Estimate:** 2 days  
**Depends on:** Phase 0  
**Exit criteria:** clean install, lint, type-check, test, and local startup work from documented commands.

- [ ] Create pnpm workspace, Next.js App Router app, FastAPI app, and shared scripts.
- [ ] Configure strict TypeScript, ESLint/Prettier, Ruff, mypy or Pyright, pytest, Vitest, and Playwright.
- [ ] Add `.env.example` with all variables described but no real values; add secret scan.
- [ ] Add Pydantic settings validation that fails startup with actionable errors for missing required keys.
- [ ] Add structured JSON logging with request IDs and secret redaction.
- [ ] Add `/healthz`, `/readyz`, OpenAPI export, and generated frontend API types.
- [ ] Add GitHub Actions: install, lint, type-check, unit tests, build, migration check, secret scan.

### Phase 2 — Database, authentication, and data access
**Estimate:** 2–3 days  
**Depends on:** Phase 1  
**Exit criteria:** authenticated user can create and list owned runs; another user cannot read, update, delete, or download them; RLS tests pass.

- [ ] Write migrations for extensions, tables, constraints, indexes, and `match_passages`.
- [ ] Enable RLS and explicit least-privilege grants on every exposed table.
- [ ] Create private `exports` storage bucket and policies.
- [ ] Set up Supabase Auth login and callback; implement session refresh.
- [ ] Implement FastAPI Supabase JWT verification and `current_user` dependency.
- [ ] Implement repository layer with mandatory `user_id` scoping.
- [ ] Add cross-tenant integration tests and SQL policy tests.
- [ ] Implement idempotent run creation and concurrency limits per user.
- [ ] Configure Supabase CLI local reset and CI migration verification.

### Phase 3 — Run API, orchestrator, planner, search, and live events
**Estimate:** 4–5 days  
**Depends on:** Phase 2  
**Exit criteria:** with real credentials, a user can start a run, watch real planning and search progress over SSE, cancel it, reconnect after refresh, and see registered sources persisted.

- [ ] Implement API schemas and error envelope.
- [ ] Implement `research_runs`, event sequencing, and `POST /research` with idempotency.
- [ ] Implement LangGraph state, graph skeleton, checkpointer, and typed event emitter.
- [ ] Implement executor, PostgreSQL advisory lock, cancellation checks, and recovery sweeper.
- [ ] Implement SSE endpoint with `Last-Event-ID` replay and heartbeat.
- [ ] Implement OpenAI structured-output wrapper with refusal/invalid-output handling.
- [ ] Implement Research Planner and schema validation.
- [ ] Implement Tavily search client with retries, budget accounting, and result normalization.
- [ ] Implement URL canonicalization and source deduplication.
- [ ] Implement source quality factors and retrieval timestamps.
- [ ] Build the frontend stream client only after SSE contract tests pass.
- [ ] Add integration tests using recorded provider fixtures; live tests remain separately tagged.

### Phase 4 — Extraction, analysis, and vector evidence
**Estimate:** 3–4 days  
**Depends on:** Phase 3  
**Exit criteria:** extracted passages are verbatim and traceable; analysis produces sub-question findings and candidate claims with valid passage IDs; retrieval/deduplication tests pass.

- [ ] Select sources for extraction using relevance, diversity, recency, and budget.
- [ ] Implement Tavily Extract integration with failure isolation per URL.
- [ ] Implement passage splitting with stable IDs, offsets, and normalized text.
- [ ] Implement embeddings and HNSW-backed similar-passage queries.
- [ ] Implement evidence selection for each sub-question.
- [ ] Implement Analysis Agent; reject any evidence reference not present in state.
- [ ] Implement claim normalization, grouping, and gap detection.
- [ ] Add a bounded gap-search loop with explicit counters.
- [ ] Test exact substring preservation and duplicate suppression.
- [ ] Build fixtures for conflicting sources, missing dates, paywalled/failed extraction, and low-quality sources.

### Phase 5 — Fact verification and report generation
**Estimate:** 4–5 days  
**Depends on:** Phase 4  
**Exit criteria:** every published claim has validated evidence or an explicit non-factual status; contradiction and unsupported-claim paths are covered by tests; report validator blocks bad citations.

- [ ] Implement deterministic quote verification against stored passages.
- [ ] Implement verification agent for entailment, refutation, partial support, and contradiction grouping.
- [ ] Implement corroboration counting across independent domains.
- [ ] Implement transparent confidence rubric and source-quality presentation data.
- [ ] Implement supported → targeted re-search/verification loop with limits.
- [ ] Implement report AST schema, section composition, and inline reference nodes.
- [ ] Implement report validator: unknown IDs, raw URL leakage, unsupported factual claims, missing references, duplicated blocks.
- [ ] Implement one bounded repair pass; reject rather than silently sanitize critical failures.
- [ ] Add adversarial tests: invented source ID, invented quotation, direct contradiction, unsupported claim, prompt injection in page text, empty evidence set.
- [ ] Add an evaluation corpus and metrics: citation precision, citation recall, unsupported-claim rate, contradiction detection rate, schema failure rate, search credits per run, latency.

### Phase 6 — Markdown and PDF exports
**Estimate:** 2 days  
**Depends on:** Phase 5  
**Exit criteria:** both formats download successfully, preserve citations and references, match the report AST, and work from cached storage after API restart.

- [ ] Implement Markdown renderer with YAML front matter, heading hierarchy, citation links, methodology, limitations, and references.
- [ ] Implement sanitized HTML renderer from the same AST.
- [ ] Implement print templates: cover metadata, table of contents, page-break rules, citation hyperlinks, references appendix.
- [ ] Implement PDF renderer and verify fonts, links, long URLs, tables, and page numbering.
- [ ] Implement private Supabase Storage caching keyed by report ID, version, and format.
- [ ] Implement authorized download endpoint with correct content type and filename.
- [ ] Add tests comparing rendered claims/citations against source AST counts.

### Phase 7 — Frontend dashboard and research workspace
**Estimate:** 5–7 days; can begin static shell in Phase 1 and integrate after Phase 3  
**Depends on:** Phase 3 API contract; complete integration after Phase 6  
**Exit criteria:** all specified screens work responsively in light and dark modes, with real runs and no placeholder data.

- [ ] Build app shell, responsive navigation, theme provider, focus states, and typography tokens.
- [ ] Build query composer with validation, advanced limits, clear scope options, and submit/error states.
- [ ] Build history page with pagination, filtering, status badges, deletion confirmation, and empty/error states.
- [ ] Build research workspace with tabs/sections for progress, sources, findings, and report.
- [ ] Build live progress: stage timeline, event log, elapsed time, budget/cancel controls, reconnect indicator.
- [ ] Build agent workflow graph showing waiting/running/completed/failed states, based on live events, with an accessible list alternative.
- [ ] Build source collection panel: filters, domain, recency, quality factors, extraction status, quoted passages, external links.
- [ ] Build findings dashboard: claims by sub-question, verification badges, evidence drawer, contradictions, unsupported claims, coverage summary.
- [ ] Build report viewer: table of contents, executive summary, sections, inline citation controls, source drawer, print styling, export menu.
- [ ] Ensure mobile layouts: stacked panels, sheets for details, no horizontal overflow, graph replaced or collapsed to a stage list.
- [ ] Add loading skeletons, retryable error states, cancelled/failed run explanations, and session-expired handling.
- [ ] Add accessibility checks for keyboard navigation, focus management, labels, contrast, and reduced motion.

### Phase 8 — Hardening, testing, and launch readiness
**Estimate:** 3–4 days  
**Depends on:** Phases 3–7  
**Exit criteria:** CI green; security checklist complete; live smoke tests pass; known limitations documented.

- [ ] Run end-to-end Playwright tests for sign-in, run creation, live progress, report viewing, exports, history, deletion, and dark mode.
- [ ] Run backend live smoke tests for typical, time-sensitive, contradictory, and sparse-evidence questions.
- [ ] Review costs and token/search budgets using `usage_ledger`.
- [ ] Verify CORS allowlists, auth failures, rate/concurrency limits, and cross-tenant denials.
- [ ] Verify logs contain no prompts with secrets, authorization headers, or sensitive full page content.
- [ ] Verify prompt-injection defenses and HTML sanitization.
- [ ] Check bundle splitting, image/font loading, React Flow bundle impact, and first-load performance.
- [ ] Verify recovery: kill a run mid-execution, restart the service, confirm resumption and event replay.
- [ ] Document known limitations: source access failures, missing dates, conflicting evidence, model uncertainty, PDF differences across fonts.

### Phase 9 — Deployment, documentation, and release
**Estimate:** 2–3 days  
**Depends on:** Phase 8  
**Exit criteria:** public production URL works; deployment is reproducible; README and deployment docs are accurate; no secrets in repository.

- [ ] Provision Supabase production project; apply migrations; configure Auth redirect URLs, storage bucket, and restricted database roles.
- [ ] Deploy FastAPI as a Render web service using Docker or documented Python build; bind `0.0.0.0:$PORT`; health check `/healthz`; attach secrets.
- [ ] Recommend a paid Render instance for no idle spin-down; document free-tier cold starts and their effect on demos.
- [ ] Deploy Next.js to Vercel with root directory `apps/web`; configure public Supabase variables and `NEXT_PUBLIC_API_BASE_URL`.
- [ ] Configure production CORS to the exact Vercel origins, including preview origins only if required.
- [ ] Add deploy workflow and post-deploy smoke test.
- [ ] Write root README: overview, architecture, features, local setup, environment table, scripts, testing, screenshots, limitations.
- [ ] Write `docs/DEPLOYMENT.md`: Supabase setup, migrations, Render service creation, Vercel setup, domain, CORS, secrets, rollback, monitoring.
- [ ] Write `docs/SECURITY.md`, `docs/FACT_VERIFICATION.md`, and API documentation.
- [ ] Run a secret scan and verify `.env` files are ignored.

**Total:** approximately 29–39 person-days, or 5–7 weeks solo. Overlapping frontend after the Phase 3 contract can compress calendar time to roughly 4–5 weeks for two engineers.

---

## 9. Dependencies

Pin exact versions in lockfiles at Phase 0; the following are functional requirements and library choices, not version claims.

### Frontend

- Next.js App Router, React, TypeScript ≥ 5.1
- Tailwind CSS plus locally owned Radix/shadcn-style primitives
- `@supabase/supabase-js`, `@supabase/ssr` for Auth sessions only
- `@tanstack/react-query` for server state and event-driven cache updates
- `eventsource-parser` for fetch-based SSE parsing
- `@xyflow/react` for the agent workflow graph
- `react-markdown`, `remark-gfm`, `rehype-sanitize` if model-authored internal content ever requires Markdown rendering; report prose still comes from the validated AST
- `next-themes`, `lucide-react`, `zod`, `react-hook-form`
- Dev: Vitest, Testing Library, Playwright, ESLint, Prettier

### Backend

- Python 3.12
- `fastapi>=0.135`, `uvicorn`
- Pydantic v2, `pydantic-settings`
- `langgraph`, `langgraph-checkpoint-postgres`
- `openai`
- `tavily-python` or a typed `httpx` client around Tavily REST
- SQLAlchemy 2 async with `psycopg` 3, `pgvector`
- `PyJWT[crypto]` for Supabase token verification
- `httpx`, `tenacity` for provider calls and retries
- `Jinja2`, `WeasyPrint` for HTML/PDF rendering
- `structlog`, `orjson`
- Dev: pytest, pytest-asyncio, respx, Ruff, mypy/Pyright, pre-commit

### External services

- Supabase: PostgreSQL, pgvector, Auth, Storage
- OpenAI API: generation and embeddings
- Tavily API: search and extraction
- Vercel: Next.js hosting
- Render: FastAPI hosting
- GitHub Actions: CI

### Required environment variables

| Location | Variables |
|---|---|
| Vercel | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `NEXT_PUBLIC_API_BASE_URL` |
| Render | `APP_ENV`, `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `SUPABASE_JWT_ISSUER`, `SUPABASE_JWT_AUDIENCE`, `SUPABASE_ANON_KEY`, `OPENAI_API_KEY`, `TAVILY_API_KEY`, `EMBEDDINGS_MODEL`, `EXPORTS_S3_BUCKET`, `LOG_LEVEL`, `RUN_TIMEOUT_SECONDS`, `MAX_SEARCH_CREDIT_PER_RUN`, `MAX_RESEARCH_LOOPS`, `SECRET_KEY`, `CORS_ALLOWED_ORIGINS`, `ALLOWED_HOSTS` |
| Local dev | same as Render + Supabase CLI connection target and optional local storage overrides |

---

## 10. Quality, Constraints, and Risks

- “Never fabricate facts or citations” is enforced by provenance invariants, not by trust in model output. The report validator and verification agent exist because model synthesis can still be wrong; the system is designed so the worst case is an explicit unsupported-claims section or a failed run, not a fabricated citation.
- Empty reachable pages, paywalled sources, missing publication dates, blocked JS rendering, and conflicting sources are expected. The design exposes them as explicit statuses.
- Provider cost and latency are unpredictable. Budgets, timeouts, and bounded loops are first-class features, not afterthoughts.
- Free-tier Render cold starts can break demos and long-running SSE sessions. Document and recommend paid tier for production.
- PDF rendering is environment-sensitive. Pin Docker and native library versions.
- The biggest delivery risk is scope creep into “more autonomous research.” Keep the graph fixed and bounded; add autonomy only through explicit budget-controlled gap-search and verification loops.

---

## 11. First Moves

1. Create the monorepo scaffold: `README.md`, root `package.json`, `pnpm-workspace.yaml`, `.env.example`, `.gitignore`, `.editorconfig`, `render.yaml`, `docker-compose.yml`, CI skeletons.
2. Create the backend app skeleton with `/healthz`, `/readyz`, Pydantic settings, structlog, OpenAPI, and the database/adapter package layout, no provider calls yet.
3. Create the frontend app skeleton with App Router layout, theme provider, Supabase client shell, and API client skeleton, no live streams yet.
4. Write the first Supabase migration: extensions and application tables without RLS yet.
5. Spike the four risky edges from Phase 0 before writing the full graph.
