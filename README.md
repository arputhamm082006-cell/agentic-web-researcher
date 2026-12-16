# AI Research Agent

Build an intelligent, AI-powered research platform that turns research questions into comprehensive, evidence-backed reports.

## What it is

A full-stack application with a Next.js dashboard and a Python FastAPI backend. Research runs execute as an observable, bounded LangGraph workflow:

**Planner → Search → Extraction → Analysis → Verification → Report**

Tavily supplies web evidence. OpenAI performs planning, extraction, synthesis, verification, and report writing through schema-validated outputs. Supabase PostgreSQL with pgvector stores runs, sources, claims, and evidence.

## Core principles

- No fabricated facts or citations.
- Every citation must reference a registered source and verified passage.
- Evidence is stored verbatim. Quotes must match retrieved content.
- Contradictions are preserved, not averaged away.
- Source quality and recency are shown transparently.
- The only evidence gateway is Tavily; the report agent never emits raw URLs.
- Provider clients need real configured credentials; there are no mocks in production paths.

## Architecture

- **Frontend:** Next.js App Router, React, TypeScript, Tailwind CSS, Supabase Auth in the browser, fetch-based SSE client.
- **Backend:** FastAPI on Render, PostgreSQL-persisted LangGraph checkpoints, typed event journal, background executor, markdown and PDF exports.
- **Data:** Supabase Postgres with pgvector, RLS enabled with deny-by-default browser policies and server-only secret access from FastAPI.
- **Deployment:** Next.js on Vercel, FastAPI on Render, Supabase for data, auth, and storage.

## Key features

- Research query interface and live progress view
- Agent workflow visualization
- Source collection panel with quality and recency metadata
- Findings dashboard with claim verification status and contradictions
- Professional report viewer with citations
- Research history
- Markdown and PDF export
- Light and dark modes

## How a research run works

1. User submits a research question.
2. Research planner creates sub-questions and search strategy.
3. Web search agent collects information from Tavily and registers sources.
4. Extraction agent organizes verbatim passages with stable IDs.
5. Analysis agent evaluates information per sub-question and builds candidate claims.
6. Fact verification agent checks important claims against evidence and surfaces contradictions and unsupported claims.
7. Report agent generates a structured report using only validated references.
8. User reviews the report and exports it.

## Run the app locally

- Start the API on `http://127.0.0.1:8000` (FastAPI, `apps/api`).
- Start the web app on `http://127.0.0.1:3000` (Next.js, `apps/web`).
- Open `http://127.0.0.1:3000` in Chrome.

## Install as a desktop app (PWA)

The web app is an installable Progressive Web App (PWA). It has a manifest, app icons, and a service worker.

1. Open `http://127.0.0.1:3000` in Chrome.
2. Click **Install app** in the sidebar or header. You can also use the install icon in the Chrome address bar.
3. The chat opens in its own window like a desktop app.

The backend must be running for chat replies. The app shell can still open offline.

## Repository

See the project tree and phase-by-phase plan in `docs/IMPLEMENTATION_PLAN.md`.

## Quick links

- [Implementation plan](/_artifact/implementation-plan)
- API, data model, fact verification, deployment, and security docs are included in the project under `docs/`.
