# Engram

> Memory That Never Forgets

Engram is a project memory system that automatically harvests, connects, and surfaces relevant information from your development workflow.

## Features

- **Knowledge Graph**: Visual representation of project memories with interactive force-directed graph
- **Smart Query**: Ask questions about your project and get contextual answers
- **Integration Management**: Connect and manage multiple data sources (GitHub, Slack, Notion, Discord, GitLab, Sentry, Linear, Jira, Confluence, Datadog, Google Docs)
- **Timeline View**: Filter memories by time to see project evolution
- **Automatic Harvesting**: Periodic ingestion of data from configured integrations

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ and pnpm (for local development)
- Python 3.12+ and uv (for local development)

### Running with Docker

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down
```

Access the application at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

### Local Development

**Backend:**
```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
pnpm install
pnpm dev
```

## Configuration

Create a `.env` file in the project root with your integration tokens:

```env
# Mock mode (set to false for production)
MOCK_MODE=true

# Integration tokens
GITHUB_TOKEN=your_token_here
SLACK_TOKEN=your_token_here
NOTION_TOKEN=your_token_here
# ... add other integration tokens as needed

# Disabled integrations (comma-separated)
DISABLED_INTEGRATIONS=
```

## Project Structure

```
engram/
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── agents/   # Harvest and query agents
│   │   ├── api/      # REST API routes
│   │   ├── integrations/  # Data source connectors
│   │   └── models/   # Pydantic models
├── frontend/         # Next.js frontend
│   ├── app/          # App router pages
│   ├── components/   # React components
│   └── lib/          # Utilities and API client
└── docker-compose.yml
```

## Technologies

- **Backend**: FastAPI, PostgreSQL, LangChain, AsyncPG
- **Frontend**: Next.js 15, React 19, Framer Motion, shadcn/ui
- **Graph**: D3.js force-directed graph
- **Deployment**: Docker

## License

MIT
