# Engram — Engineering memory that never forgets

**Session:** ses_0e0bf9223ffeesndXWwJ5VpNzI
**Started:** 7/2/2026

---

## Architecture

```
GitHub Integration  ─┐
Slack Integration   ─┤──► Harvest Agent ──► Cognee (Postgres)
Notion Integration  ─┘         │
                               ▼
                        Surface Agent ──► improve() loops
                               │
                               ▼
                        Query Agent ──► FastAPI ──► Next.js BFF ──► Frontend (Next.js + D3)
```

**Tech Stack:**
- **Backend:** FastAPI + Python 3.12 + **uv** (pyproject.toml, uv.lock)
- **Frontend:** Next.js 14 + React 18 + **pnpm** (pnpm-lock.yaml)
- **BFF:** Next.js API Routes (proxies to FastAPI backend)
- **Database:** PostgreSQL 16 + Cognee vector store
- **Build:** Docker + docker-compose

### Node Types
- 🟠 Decision
- 🔴 Bug
- 🟢 Fix
- 🔵 Feature
- ⚪ Person
- 🟣 Convention

### 3 Agents

1. **Harvest Agent** — Pulls from integrations, classifies as typed nodes, `remember`s into Cognee
2. **Surface Agent** — After each ingestion batch: `recall` related nodes, `improve` connections, merge duplicates, `forget` stale nodes (showcases all 4 Cognee lifecycle APIs)
3. **Query Agent** — Powers Ask Anything bar: plain English → `recall` → answer + source nodes

---

## Completed

- [x] Monorepo scaffold (docker-compose, .gitignore, root package.json)
- [x] FastAPI scaffold (config, models, CORS, entry point)
- [x] CogneeClient with in-memory fallback (remember/recall/improve/forget + merge/stats)
- [x] Harvest agent with 8 mock nodes across all 6 types
- [x] Surface agent (dedup, forget stale, relate nodes by tags/keywords)
- [x] Query agent (recall → rank → synthesize)
- [x] GitHub integration (PyGithub: issues, PRs, labels)
- [x] Slack integration (conversations_history, message classification)
- [x] Notion integration (database search, page title extraction)
- [x] REST API routes (ingest, surface, query, graph, stats, forget)
- [x] Next.js + Tailwind scaffold (dark theme, Dockerfile)
- [x] D3 force-directed graph (color-coded nodes, drag, click)
- [x] AskBar component (plain English query input)
- [x] NodePanel component (detail panel on click)
- [x] TimelineSlider component (range input)
- [x] API client (fetchGraph, queryMemories, triggerIngest, triggerSurface)
- [x] Main page layout (header + graph + panel + timeline)
- [x] Timeline slider filters graph by `created_at` (cuts off older nodes + prunes edges)
- [x] Edge hover tooltip showing relationship text
- [x] Real Cognee API calls wired alongside in-memory fallback
- [x] Pre-seed from real open-source repo via `POST /api/seed?repo=org/repo`
- [x] **Tech modernization: migrated to pnpm + uv, created Next.js BFF layer** (7/4/2026)

### Commits
```
d935927 feat(frontend): wire timeline slider to filter graph by created_at
c86fb74 chore(root): add PLAN.md as master doc and add AGENTS.md to gitignore
c19b4e9 feat(frontend): wire main page layout with API client and memory graph interactions
a987f84 feat(frontend): add D3 force graph, AskBar, NodePanel, and TimelineSlider components
cf8ab40 feat(frontend): scaffold Next.js app with Tailwind and dark theme
fc1254b feat(backend): wire REST API routes and FastAPI application entry point
3abbfbd feat(backend): add GitHub, Slack, and Notion integrations with graceful fallback
2d38e09 feat(backend): add Surface agent (improve/merge/forget) and Query agent (recall-based Q&A)
bec3088 feat(backend): add Harvest agent with mock data seeding for demo mode
a15183e feat(backend): implement CogneeClient with in-memory fallback and all 4 lifecycle APIs
320fb00 feat(backend): add FastAPI scaffold with config and data models
733eae8 chore(root): scaffold monorepo with docker-compose and gitignore
```

---

## Remaining

### Priority 1 — Demo-critical ✅
- [x] Timeline slider actually filters graph nodes by `created_at`
- [x] Edge hover tooltip showing relationship text (*"this fix resolved this bug"*)
- [x] Wire real Cognee + Postgres (cognee.add / cognee.search alongside in-memory fallback)
- [x] Pre-seed from real open-source repo (`POST /api/seed?repo=org/repo&limit=20`)

### Priority 2 — UX complete
- [ ] Loading/error states (spinners, skeletons, error toasts)
- [ ] Node type color legend in the UI (matching 🟠🔴🟢🔵⚪🟣)
- [ ] Clear highlights between AskBar queries (reset + re-highlight cleanly)
- [ ] Hover edge → highlight connected nodes

### Priority 3 — Production-ready
- [ ] Backend unit tests (agents, integrations, cognee client)
- [ ] API integration tests
- [ ] Edge labels on graph (relationship text on or near edges)
- [ ] Responsive layout, empty states, keyboard shortcuts
- [ ] CORS hardening and production config

---

## Fallback Priority (if time runs out)
1. GitHub-only demo — still a complete, compelling demo ✅ (already built)
2. Drop timeline slider — graph without it still looks great ✅ (already built)
3. Pre-seed Cognee with real open source repo data — graph is rich on day 1
