# Engram — Engineering memory that never forgets

**Session:** ses_0e0bf9223ffeesndXWwJ5VpNzI
**Started:** 7/2/2026

---

## Architecture

```
CURRENT (3 integrations):
GitHub Integration  ─┐
Slack Integration   ─┤──► Harvest Agent ──► Cognee (Postgres)
Notion Integration  ─┘         │
                               ▼
                        Surface Agent ──► improve() loops
                               │
                               ▼
                        Query Agent ──► FastAPI ──► Next.js BFF ──► Frontend (Next.js + D3)

PLANNED (11 integrations):
Code:         GitHub, GitLab
Communication: Slack, Discord
Notes:        Notion, Confluence, Google Docs
PM:           Jira, Linear
Observability: Sentry, Datadog
                    ↓
              Harvest Agent ──► Cognee (Postgres)
                    ↓
              Surface Agent ──► improve() loops
                    ↓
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
- [x] **Phase 1 Integrations: Discord, GitLab, Sentry** (7/4/2026)

### Commits
```
<commit-hash> feat: Phase 1 integrations complete — Discord/GitLab/Sentry improvements, tests, config
52f423e feat: P3 production-ready — tests, edge labels, responsive layout, CORS hardening
61d4a99 feat(frontend): add loading/error states, color legend, edge-node highlight, clean query reset
563b44d chore(root): mark all P0 tasks as completed in PLAN.md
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

### Priority 2 — UX complete ✅
- [x] Loading/error states (spinners, error toasts for all API failures)
- [x] Node type color legend in the UI (6 colored dots with labels)
- [x] Clear highlights between AskBar queries (reset + re-highlight cleanly)
- [x] Hover edge → highlight connected nodes (purple stroke on connected nodes)

### Priority 3 — Production-ready ✅
- [x] Backend unit tests (54 tests: models, cognee client, agents, API endpoints)
- [x] API integration tests (all endpoints: shape, validation, error codes)
- [x] Edge labels on graph (relationship text at midpoint, visible at 40% opacity, full on hover)
- [x] Responsive layout (mobile header stacking, bottom-sheet NodePanel, fluid graph container)
- [x] Empty states (no-memories message with Harvest hint)
- [x] Keyboard shortcuts (Escape to close panel/clear query/highlights)
- [x] CORS hardening (restricted origins in production mode, permissive in mock)

---

## Connector Ecosystem Expansion

**Goal:** Expand from 3 integrations (GitHub, Slack, Notion) to 11 total sources covering communication, code, PM, docs, and observability.

**New Integrations (8 total):**
1. **Discord** — Engineering discussions, decisions, bug reports
2. **GitLab** — Alternative code hosting (issues, MRs, reviews)
3. **Jira** — Enterprise project management and issue tracking
4. **Linear** — Modern PM tool with GraphQL API
5. **Confluence** — Wiki pages, ADRs, design docs, RFCs
6. **Sentry** — Error tracking, bug patterns, resolutions
7. **Datadog** — Monitoring alerts, incidents, SLO definitions
8. **Google Docs** — RFC docs and design docs from Google Workspace

**Timeline:** 12-17 developer days (96-137 hours)
- **Phase 1** (Quick wins): Discord + GitLab + Sentry — 3-4 days
- **Phase 2** (High-value): Linear + Jira — 3-4 days
- **Phase 3** (Advanced): Confluence + Datadog + Google Docs — 5.5-7.5 days
- **Testing & Docs**: 1 day

### Phase 1: Quick Wins (3-4 days)

#### Task 1: Project Setup & Shared Infrastructure (2-3 hours)
- [x] Add Phase 1 credential fields to `backend/app/config.py`:
  - `discord_token`, `gitlab_token`, `gitlab_url`, `sentry_token`, `sentry_org`, `sentry_project`
- [x] Add Phase 1 dependencies to `backend/pyproject.toml`:
  - `python-gitlab>=4.0.0` (Discord/Sentry use httpx, already present)
- [x] Add remaining credential fields for Phase 2-3 integrations
- [x] Add remaining dependencies for Phase 2-3 integrations
- [x] Run `uv sync` to install and update `uv.lock`
- [x] Update `.env.example` with all credential fields

#### Task 2: Discord Integration (8-12 hours)
- [x] Create `backend/app/integrations/discord.py`
  - Uses httpx to call Discord REST API (lighter than discord.Client)
  - Fetches guilds → text channels → messages (up to 20 per channel, 5 channels, 3 guilds)
  - Classifies: bug/crash/error/broken/fail → Bug, else → Decision
  - Returns nodes with Discord message URLs
- [x] Fetch messages from configured channels (last 100) — currently 20
- [x] Classify: add "decided" → Decision, "fixed" → Fix, "feature" → Feature support
- [x] Extract Discord users → Person nodes
- [x] Handle rate limits (50 req/sec, respect Retry-After headers)
- [x] Register in `HarvestAgent.__init__()` with `if settings.discord_token`
- [x] Add mock Discord data (decisions, bugs, persons) to `_seed_mock_data()`
- [x] Unit tests: mock Discord client, test classification, person extraction
- [ ] Integration test with test Discord server
- [ ] **Complexity:** 🟢 Low | **Effort:** 1-1.5 days

#### Task 3: GitLab Integration (6-10 hours)
- [x] Create `backend/app/integrations/gitlab.py`
  - Initializes `python-gitlab` client
  - Fetches user projects (membership, updated, 5 projects)
  - Fetches issues (state=all, last 10) → map labels to Bug/Feature
  - Fetches merge requests (state=all, last 10) → map to Fix/Feature
  - Supports self-hosted GitLab instances via `gitlab_url`
  - Returns nodes with GitLab URLs
- [x] Extract GitLab users → Person nodes
- [x] Reuse GitHub classification logic (80% code overlap)
- [x] Register in `HarvestAgent.__init__()` with `if settings.gitlab_token`
- [x] Add mock GitLab data (bugs, features, persons) to `_seed_mock_data()`
- [x] Unit tests: mock GitLab fetch, test person extraction, dedup
- [ ] Integration test with gitlab.com test project
- [ ] **Complexity:** 🟢 Low | **Effort:** 0.75-1.25 days

#### Task 4: Sentry Integration (8-12 hours)
- [x] Create `backend/app/integrations/sentry.py`
  - Uses httpx to call Sentry REST API (equivalent to requests)
  - Fetches issues (grouped errors) for organization/project
  - Filters: last 90 days via statsPeriod parameter
  - Maps all issues → Bug nodes
  - Uses culprit as summary, includes count/first_seen/last_seen metadata
  - Returns nodes with Sentry issue URLs
- [x] Map resolved issues → Bug + Fix node pairs
- [x] Extract stack trace first line as summary (via metadata.entries frames)
- [x] Link to GitHub issues via metadata if available
- [x] Register in `HarvestAgent.__init__()` with `if settings.sentry_token`
- [x] Add mock Sentry data (Bug + Fix pairs) to `_seed_mock_data()`
- [x] Unit tests: mock Sentry API, test Bug/Fix pairing, stack trace extraction, GitHub issue linking
- [ ] Integration test with Sentry test organization
- [ ] **Complexity:** 🟢 Low-Medium | **Effort:** 1-1.5 days

**Phase 1 Deliverable:** 3 new connectors (Discord, GitLab, Sentry) demonstrating communication, code, and observability integration

---

### Phase 2: High-Value Tools (3-4 days)

#### Task 5: Linear Integration (10-14 hours)
- [ ] Create `backend/app/integrations/linear.py`
  - Install `gql` for GraphQL client
  - Initialize GraphQL client with Linear API key
  - Write GraphQL query for issues (last 50, ordered by updatedAt)
  - Fetch: id, title, description, state, labels, url, createdAt, assignee
  - Classify based on labels: "bug" → Bug, "feature" → Feature
  - For completed bugs → create Fix node
  - Extract assignee → Person node
  - Handle cursor-based pagination
  - Return nodes with Linear URLs
- [ ] Register in `HarvestAgent.__init__()` with `if settings.linear_api_key`
- [ ] Add mock Linear data to `_seed_mock_data()`
- [ ] Unit tests: mock GraphQL responses, test pagination, label classification
- [ ] Integration test with Linear workspace
- [ ] **Complexity:** 🟡 Low-Medium | **Effort:** 1.25-1.75 days

#### Task 6: Jira Integration (12-18 hours)
- [ ] Create `backend/app/integrations/jira.py`
  - Initialize `jira` SDK client with URL, email, API token
  - Use JQL to fetch recent issues: `"updated >= -30d ORDER BY updated DESC"`
  - Map issue types: "Bug" → Bug, "Story"/"Task" → Feature, "Epic" → Decision
  - Extract workflow transitions: status "Done" for bugs → create Fix node
  - Handle custom fields via `jira_custom_field_mapping` config
  - Extract reporter/assignee → Person nodes
  - Return nodes with Jira URLs
- [ ] Create flexible custom field mapping configuration system
- [ ] Register in `HarvestAgent.__init__()` with `if settings.jira_token`
- [ ] Add mock Jira data (varied issue types) to `_seed_mock_data()`
- [ ] Unit tests: mock JIRA client, test JQL, custom fields, classification
- [ ] Integration test with Jira Cloud test instance
- [ ] **Complexity:** 🟡 Medium | **Effort:** 1.5-2.25 days

**Phase 2 Deliverable:** Project management integration complete (Linear + Jira), linking tickets to code and decisions

---

### Phase 3: Documentation & Monitoring (5.5-7.5 days)

#### Task 7: Confluence Integration (14-20 hours)
- [ ] Create `backend/app/integrations/confluence.py`
  - Initialize `atlassian-python-api` Confluence client
  - Search with CQL: `'type=page AND (title~"ADR" OR title~"RFC" OR label="decision")'`
  - Fetch page content (storage format HTML)
  - Parse HTML with `BeautifulSoup` to extract headings and paragraphs
  - Classify: "ADR" in title → Decision, "How to" → Convention, technical specs → Feature
  - Handle page hierarchy (parent/child relationships)
  - Extract page author → Person node
  - Extract comments as additional context
  - Return nodes with Confluence page URLs
- [ ] Add space filtering via `confluence_space_keys` config
- [ ] Register in `HarvestAgent.__init__()` with `if settings.confluence_token`
- [ ] Add mock Confluence data (ADR/RFC nodes) to `_seed_mock_data()`
- [ ] Unit tests: mock Confluence API, test HTML parsing, ADR detection heuristics
- [ ] Integration test with Confluence Cloud test space
- [ ] **Complexity:** 🟡 Medium | **Effort:** 1.75-2.5 days

#### Task 8: Datadog Integration (12-16 hours)
- [ ] Create `backend/app/integrations/datadog.py`
  - Initialize `datadog-api-client` with API key + App key
  - Fetch monitors (alerts) via MonitorsApi → map to Convention (threshold definitions)
  - Fetch incidents (last 30 days) via IncidentsApi → map to Bug
  - For resolved incidents → create Fix node
  - Extract SLO definitions → map to Convention/Decision
  - Link to Datadog dashboard URLs
  - Handle rate limits (~3600 req/hour)
- [ ] Add monitor tag filtering via `datadog_monitor_tags` config
- [ ] Register in `HarvestAgent.__init__()` with `if settings.datadog_api_key`
- [ ] Add mock Datadog data (monitoring context) to `_seed_mock_data()`
- [ ] Unit tests: mock Datadog client, test monitor/incident parsing, Bug/Fix pairing
- [ ] Integration test with Datadog test account
- [ ] **Complexity:** 🟡 Medium | **Effort:** 1.5-2 days

#### Task 9: Google Docs Integration (18-24 hours) — OPTIONAL
- [ ] Create `backend/app/integrations/google_docs.py`
  - Set up Google Cloud Project + OAuth2 credentials (1 hour setup)
  - Implement OAuth2 flow with refresh token handling (complex)
  - Initialize Google Drive API v3 + Docs API v1 clients
  - Search Drive: `"mimeType='application/vnd.google-apps.document' and (name contains 'RFC' or name contains 'Design')"`
  - Fetch doc content via Docs API (JSON structure)
  - Parse structured content (paragraphs, headings, lists, tables)
  - Classify: "RFC" → Decision, "Design Doc" → Feature
  - Extract comments and suggestions
  - Extract last modifier → Person node
  - Handle shared drives (requires special permissions)
  - Return nodes with Google Docs URLs
- [ ] Implement token refresh and expiration handling
- [ ] Add OAuth token storage via `google_docs_token_path` config
- [ ] Register in `HarvestAgent.__init__()` with `if settings.google_docs_credentials_path`
- [ ] Add mock Google Docs data to `_seed_mock_data()`
- [ ] Unit tests: mock Google API clients, test OAuth refresh, doc parsing
- [ ] Integration test with test Google Workspace (requires OAuth setup)
- [ ] **Complexity:** 🔴 High | **Effort:** 2.25-3 days | **Recommendation:** Consider skipping if timeline is tight

**Phase 3 Deliverable:** Full knowledge capture pipeline (tickets → code → docs → metrics → wikis)

---

### Phase 4: Integration Testing & Documentation (1 day)

#### Task 10: End-to-End Testing & Documentation (6-8 hours)
- [ ] Create `backend/tests/test_all_integrations.py`
  - E2E test: Set up test credentials for all sources, run HarvestAgent, verify all node types present
  - Performance test: Full harvest from all sources completes in < 5 minutes
  - Deduplication test: Verify no duplicate nodes across sources
  - Surface agent test: Verify cross-source relationships are created
- [ ] Update `.env.example` with complete credential documentation
- [ ] Create `docs/INTEGRATIONS.md`:
  - Setup guide for each integration (how to get API tokens)
  - Configuration examples for each source
  - Troubleshooting common issues (rate limits, auth errors)
  - Mock mode usage (demo without credentials)
- [ ] Update `PLAN.md` completion status
- [ ] Update architecture diagram to show all 11 integrations

**Final Deliverable:** Unified engineering memory graph with 11 data sources (GitHub, Slack, Notion, Discord, GitLab, Jira, Linear, Confluence, Sentry, Datadog, optionally Google Docs)

---

### Success Criteria

1. ✅ All 8 new integrations extend `BaseIntegration` and implement `async def fetch() -> list[EngramNode]`
2. ✅ Each integration auto-registers in `HarvestAgent` when credentials are present
3. ✅ Mock mode provides demo data for all integrations (works without external credentials)
4. ✅ All integrations have unit tests with 90%+ coverage
5. ✅ Integration tests pass with test accounts for each service
6. ✅ Documentation provides clear setup instructions for obtaining API credentials
7. ✅ Graph displays nodes from all sources with correct colors and types
8. ✅ Surface agent successfully relates nodes across different sources
9. ✅ Query agent can answer questions using context from all 11 sources
10. ✅ Performance: Full harvest from all sources completes in < 5 minutes

---

### Effort Matrix

| Integration | Complexity | Hours | Days | Priority | ROI |
|------------|-----------|-------|------|----------|-----|
| Discord | 🟢 Low | 8-12 | 1-1.5 | High | ⭐⭐⭐⭐ |
| GitLab | 🟢 Low | 6-10 | 0.75-1.25 | Medium | ⭐⭐⭐⭐ |
| Sentry | 🟢 Low-Med | 8-12 | 1-1.5 | High | ⭐⭐⭐⭐⭐ |
| Linear | 🟡 Low-Med | 10-14 | 1.25-1.75 | High | ⭐⭐⭐⭐ |
| Datadog | 🟡 Medium | 12-16 | 1.5-2 | Medium | ⭐⭐⭐ |
| Jira | 🟡 Medium | 12-18 | 1.5-2.25 | High | ⭐⭐⭐⭐ |
| Confluence | 🟡 Medium | 14-20 | 1.75-2.5 | Medium | ⭐⭐⭐ |
| Google Docs | 🔴 High | 18-24 | 2.25-3 | Low | ⭐⭐ |

**Total:** 88-126 hours (11-16 developer days) excluding setup and testing

---

### Risk Mitigation

**Low Risk (Green):**
- Discord: Mature SDK, simple bot token auth
- GitLab: Well-trodden path, mirrors GitHub integration (80% code reuse)
- Sentry: Clean REST API, focused scope

**Medium Risk (Yellow):**
- Linear: GraphQL learning curve, but excellent documentation
- Jira: Custom field variations between instances (need flexible config system)
- Datadog: Multiple API surfaces (monitors, incidents, SLOs) to coordinate
- Confluence: Content parsing complexity (HTML storage format, macros)

**High Risk (Red):**
- Google Docs: OAuth2 flow complexity, requires web callback UI, token management, consider skipping initially

**Mitigation Strategies:**
1. **OAuth Complexity:** Implement Google Docs last, skip if timeline is tight
2. **Custom Fields:** Create flexible Jira configuration with sensible defaults
3. **Rate Limits:** Implement exponential backoff, respect Retry-After headers globally
4. **GraphQL Learning Curve:** Allocate extra time for Linear setup, use GraphQL playground for testing
5. **Content Parsing:** Use BeautifulSoup for Confluence, focus on headings/structure first, then details

---

### Recommended Delivery Strategy

**Minimum Viable Product (1 week):**
- Phase 1 only: Discord + GitLab + Sentry (5 total integrations)
- Demonstrates communication + code + observability pipeline
- **Effort:** 3-4 days implementation + 1 day testing

**Full Feature Set (2-3 weeks):**
- Phase 1 + Phase 2: Add Linear + Jira (7 total integrations)
- Complete project management integration
- **Effort:** 6-8 days implementation + 1 day testing

**Advanced (3-4 weeks):**
- All phases including Confluence + Datadog (9 total integrations, skip Google Docs)
- Full knowledge capture pipeline
- **Effort:** 11.5-15.5 days implementation + 1 day testing

**Complete (4+ weeks):**
- All 8 new integrations including Google Docs (11 total integrations)
- **Effort:** 14-19 days implementation + 1 day testing

---

## Fallback Priority (if time runs out)
1. GitHub-only demo — still a complete, compelling demo ✅ (already built)
2. Drop timeline slider — graph without it still looks great ✅ (already built)
3. Pre-seed Cognee with real open source repo data — graph is rich on day 1
