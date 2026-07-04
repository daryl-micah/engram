from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth import require_auth
from app.agents.harvest_agent import HarvestAgent
from app.agents.surface_agent import SurfaceAgent
from app.agents.query_agent import QueryAgent
from app.models.nodes import (
    QueryRequest, QueryResponse, GraphResponse, MemoryStats,
    IntegrationsResponse, IntegrationInfo, IntegrationStatus,
    IntegrationToggleResponse, IntegrationTestResponse
)
from app.services.cognee_client import CogneeClient
from app.config import settings
from app.integrations.base import BaseIntegration
from app.integrations.github import GitHubIntegration
from app.integrations.slack import SlackIntegration
from app.integrations.notion import NotionIntegration
from app.integrations.discord import DiscordIntegration
from app.integrations.gitlab import GitLabIntegration
from app.integrations.sentry import SentryIntegration
from app.integrations.linear import LinearIntegration
from app.integrations.jira import JiraIntegration
from app.integrations.google_docs import GoogleDocsIntegration
from app.integrations.datadog import DatadogIntegration
from app.integrations.confluence import ConfluenceIntegration

router = APIRouter()

# Single shared memory store: all agents and routes read/write the same
# CogneeClient so ingested nodes are visible to /graph, /query, /surface, /stats.
cognee = CogneeClient()
harvest = HarvestAgent(cognee=cognee)
surface = SurfaceAgent(cognee=cognee)
query_agent = QueryAgent(cognee=cognee)


@router.post("/ingest", dependencies=[Depends(require_auth)])
async def ingest():
    nodes = await harvest.run()
    return {"ingested": len(nodes)}


@router.post("/surface", dependencies=[Depends(require_auth)])
async def surface_run():
    result = await surface.run()
    return result


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    return await query_agent.run(req.question)


@router.get("/graph", response_model=GraphResponse)
async def get_graph():
    nodes, edges = await cognee.get_graph()
    return GraphResponse(nodes=nodes, edges=edges)


@router.get("/stats", response_model=MemoryStats)
async def memory_stats():
    return await cognee.stats()


@router.post("/forget", dependencies=[Depends(require_auth)])
async def forget(older_than_days: int = 30):
    stale = await cognee.forget(older_than_days=older_than_days)
    return {"forgotten": len(stale)}


@router.post("/seed", dependencies=[Depends(require_auth)])
async def seed(repo: str = Query(default="vercel/next.js"), limit: int = Query(default=20)):
    nodes = await harvest.seed_from_repo(repo, limit=limit)
    if not nodes:
        raise HTTPException(status_code=502, detail=f"Failed to seed from {repo}")
    return {"seeded": len(nodes), "repo": repo}


# Integration management endpoints
INTEGRATION_CONFIGS = {
    "github": {"token_field": "github_token", "display_name": "GitHub"},
    "slack": {"token_field": "slack_token", "display_name": "Slack"},
    "notion": {"token_field": "notion_token", "display_name": "Notion"},
    "discord": {"token_field": "discord_token", "display_name": "Discord"},
    "gitlab": {"token_field": "gitlab_token", "display_name": "GitLab"},
    "sentry": {"token_field": "sentry_token", "display_name": "Sentry"},
    "linear": {"token_field": "linear_api_key", "display_name": "Linear"},
    "jira": {"token_field": "jira_token", "display_name": "Jira"},
    "confluence": {"token_field": "confluence_token", "display_name": "Confluence"},
    "datadog": {"token_field": "datadog_api_key", "display_name": "Datadog"},
    "google_docs": {"token_field": "google_docs_credentials_path", "display_name": "Google Docs"},
}

# Explicit name -> class registry. Preferred over deriving a class name from the
# slug via __import__/getattr, which silently breaks on casing (e.g. "github"
# -> "GithubIntegration", but the real class is "GitHubIntegration").
INTEGRATION_CLASSES: dict[str, type[BaseIntegration]] = {
    "github": GitHubIntegration,
    "slack": SlackIntegration,
    "notion": NotionIntegration,
    "discord": DiscordIntegration,
    "gitlab": GitLabIntegration,
    "sentry": SentryIntegration,
    "linear": LinearIntegration,
    "jira": JiraIntegration,
    "confluence": ConfluenceIntegration,
    "datadog": DatadogIntegration,
    "google_docs": GoogleDocsIntegration,
}


def _get_integration_status(name: str, config: dict) -> IntegrationStatus:
    """Determine integration status based on token presence."""
    token_value = getattr(settings, config["token_field"], "")
    if not token_value:
        return IntegrationStatus.missing
    return IntegrationStatus.configured


def _is_integration_enabled(name: str) -> bool:
    """Check if integration is enabled (not in disabled list)."""
    disabled = settings.disabled_integrations.split(",")
    disabled = [d.strip().lower() for d in disabled if d.strip()]
    return name.lower() not in disabled


@router.get("/integrations", response_model=IntegrationsResponse)
async def get_integrations():
    """Get status of all integrations."""
    integrations = []
    
    for name, config in INTEGRATION_CONFIGS.items():
        status = _get_integration_status(name, config)
        enabled = _is_integration_enabled(name)
        
        integrations.append(IntegrationInfo(
            name=name,
            display_name=config["display_name"],
            status=status,
            enabled=enabled,
            mock_mode=settings.mock_mode
        ))
    
    return IntegrationsResponse(integrations=integrations)


@router.post(
    "/integrations/{name}/toggle",
    response_model=IntegrationToggleResponse,
    dependencies=[Depends(require_auth)],
)
async def toggle_integration(name: str):
    """Toggle integration on/off by updating disabled_integrations config."""
    if name not in INTEGRATION_CONFIGS:
        raise HTTPException(status_code=404, detail=f"Integration '{name}' not found")
    
    # Parse current disabled list
    disabled = settings.disabled_integrations.split(",")
    disabled = [d.strip().lower() for d in disabled if d.strip()]
    
    # Toggle the integration
    name_lower = name.lower()
    if name_lower in disabled:
        disabled.remove(name_lower)
        enabled = True
    else:
        disabled.append(name_lower)
        enabled = False
    
    # Update settings (Note: This only updates in-memory. For persistence,
    # the frontend should write to .env or a config file)
    settings.disabled_integrations = ",".join(disabled)
    
    return IntegrationToggleResponse(name=name, enabled=enabled)


@router.post(
    "/integrations/{name}/test",
    response_model=IntegrationTestResponse,
    dependencies=[Depends(require_auth)],
)
async def test_integration(name: str):
    """Test integration connection."""
    if name not in INTEGRATION_CONFIGS:
        raise HTTPException(status_code=404, detail=f"Integration '{name}' not found")
    
    config = INTEGRATION_CONFIGS[name]
    token_value = getattr(settings, config["token_field"], "")
    
    if not token_value:
        return IntegrationTestResponse(
            name=name,
            success=False,
            message=f"No token configured for {config['display_name']}"
        )
    
    if settings.mock_mode:
        return IntegrationTestResponse(
            name=name,
            success=True,
            message=f"Mock mode enabled - {config['display_name']} would be tested with real API"
        )
    
    # In real mode, actually probe the integration by running a fetch. This
    # exercises the real API/token rather than only confirming the class can be
    # instantiated (which would "succeed" even with an invalid token).
    integration_class = INTEGRATION_CLASSES.get(name)
    if integration_class is None:
        return IntegrationTestResponse(
            name=name,
            success=False,
            message=f"No integration implementation registered for {config['display_name']}"
        )

    try:
        integration = integration_class()
        nodes = await integration.fetch()
        return IntegrationTestResponse(
            name=name,
            success=True,
            message=f"Connected to {config['display_name']} — fetched {len(nodes)} item(s)"
        )
    except Exception as e:
        return IntegrationTestResponse(
            name=name,
            success=False,
            message=f"Connection failed: {str(e)}"
        )
