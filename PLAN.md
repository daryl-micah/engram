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
                        Query Agent ──► REST API ──► Frontend (Next.js + D3)
```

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

### Commits
```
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

### Priority 1 — Demo-critical
- [ ] Timeline slider actually filters graph nodes by `created_at`
- [ ] Edge hover tooltip showing relationship text (*"this fix resolved this bug"*)
- [ ] Wire real Cognee + Postgres (replace in-memory fallback with `cognee.init()`)
- [ ] Pre-seed from real open-source repo (option to bootstrap from eg. Next.js git log)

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
