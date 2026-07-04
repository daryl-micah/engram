# Tech Stack Modernization (July 4, 2026)

## Summary

Successfully modernized the Engram codebase with modern package management and architecture patterns.

## Changes Made

### 1. Backend Migration to uv
- **Before:** Used `requirements.txt` with virtual env
- **After:** Uses `pyproject.toml` + `uv.lock` for dependency management
- **Benefits:**
  - Faster dependency resolution and installation
  - Lock file for reproducible builds
  - Modern Python packaging standard (PEP 621)
  - Automatic virtual environment management

**Files:**
- Created `backend/pyproject.toml` with project metadata and dependencies
- Auto-generated `backend/uv.lock` for locked dependencies
- Updated `backend/Dockerfile` to use `uv sync`

### 2. Frontend with pnpm
- **Status:** Already using pnpm (no changes needed)
- **Verified:** `frontend/pnpm-lock.yaml` present and working
- **Updated:** `frontend/Dockerfile` to use `--frozen-lockfile`

### 3. Next.js BFF (Backend-for-Frontend) Layer
- **Created:** 4 API routes in `frontend/app/api/`:
  - `/api/graph` - Fetches knowledge graph data
  - `/api/query` - Handles natural language queries
  - `/api/ingest` - Triggers data ingestion
  - `/api/surface` - Runs surface agent

- **Benefits:**
  - Decouples frontend from backend API changes
  - Enables server-side data fetching
  - Simplifies CORS and authentication handling
  - Better error handling and logging
  - Can add caching, rate limiting, etc.

**Files:**
- `frontend/app/api/graph/route.ts`
- `frontend/app/api/query/route.ts`
- `frontend/app/api/ingest/route.ts`
- `frontend/app/api/surface/route.ts`
- Updated `frontend/lib/api.ts` to use BFF routes
- Created `frontend/.env.example` with `BACKEND_URL`

### 4. Docker Updates
- **Backend Dockerfile:** Uses uv for dependency management
- **Frontend Dockerfile:** Explicitly uses pnpm with frozen lockfile
- **docker-compose.yml:** Updated environment variables for BFF communication

### 5. Scripts Modernization
Updated `package.json` scripts:
```json
{
  "backend": "cd backend && uv run uvicorn app.main:app --reload --port 8000",
  "frontend": "cd frontend && pnpm dev",
  "dev": "concurrently \"pnpm run backend\" \"pnpm run frontend\"",
  "backend:sync": "cd backend && uv sync",
  "frontend:install": "cd frontend && pnpm install",
  "setup": "pnpm run backend:sync && pnpm run frontend:install"
}
```

### 6. Bug Fixes
- Fixed TypeScript type issues in `ForceGraph.tsx` for D3 v7 compatibility
- Properly typed D3 `SimulationNodeDatum` extensions

## Usage

### Development Setup
```bash
# Install all dependencies
pnpm run setup

# Start development servers (backend + frontend)
pnpm run dev

# Or start individually
pnpm run backend
pnpm run frontend
```

### Docker
```bash
# Start all services
docker compose up

# Start just the database
pnpm run db
```

### Backend Commands
```bash
cd backend

# Sync dependencies
uv sync

# Run server
uv run uvicorn app.main:app --reload --port 8000

# Add a new dependency
uv add <package-name>
```

### Frontend Commands
```bash
cd frontend

# Install dependencies
pnpm install

# Development
pnpm dev

# Build
pnpm build

# Production
pnpm start
```

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  Browser (React/Next.js Frontend)                   │
└───────────────────┬─────────────────────────────────┘
                    │ HTTP
┌───────────────────▼─────────────────────────────────┐
│  Next.js BFF (API Routes)                           │
│  - /api/graph                                        │
│  - /api/query                                        │
│  - /api/ingest                                       │
│  - /api/surface                                      │
└───────────────────┬─────────────────────────────────┘
                    │ HTTP (server-side)
┌───────────────────▼─────────────────────────────────┐
│  FastAPI Backend                                     │
│  - Cognee integration                                │
│  - Agent orchestration                               │
│  - GitHub/Slack/Notion integrations                  │
└───────────────────┬─────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────┐
│  PostgreSQL + Cognee Vector Store                    │
└─────────────────────────────────────────────────────┘
```

## Dependencies

### Backend (Python 3.12+)
- FastAPI 0.139+
- uvicorn 0.50+
- cognee 1.2.2+
- SQLAlchemy 2.0.51+
- asyncpg 0.31+
- pydantic 2.13+
- PyGithub, slack-sdk, notion-client

### Frontend (Node 20+)
- Next.js 14.2+
- React 18.3+
- D3.js 7.9+
- TailwindCSS 3.4+
- TypeScript 5.6+

## Testing

### Backend
```bash
cd backend
uv run pytest
```

### Frontend
```bash
cd frontend
pnpm run build  # Type checking + build
```

## Next Steps

Consider adding:
1. API response caching in BFF layer
2. Request/response logging middleware
3. Rate limiting
4. Authentication/authorization in BFF
5. Error boundary components in frontend
6. Loading states and skeletons
7. End-to-end tests

---

**Migration completed:** July 4, 2026  
**Verified:** Backend starts, frontend builds, BFF routes functional
