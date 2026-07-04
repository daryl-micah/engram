from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth import require_auth, optional_auth
from app.agents.harvest_agent import HarvestAgent
from app.agents.surface_agent import SurfaceAgent
from app.agents.query_agent import QueryAgent
from app.models.nodes import (
    QueryRequest, QueryResponse, GraphResponse, MemoryStats,
    IntegrationsResponse, IntegrationInfo, IntegrationStatus, IntegrationField,
    IntegrationToggleResponse, IntegrationTestResponse,
    IntegrationConnectRequest, IntegrationConnectResponse,
)
from app.config import settings
from app.integrations.registry import REGISTRY, env_configured
from app.services.credential_vault import vault
from app.services.memory import registry as memory_registry, user_id_from_claims

router = APIRouter()


# --- Memory endpoints (scoped to the signed-in user) --------------------

@router.post("/ingest")
async def ingest(claims: dict | None = Depends(require_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    agent = HarvestAgent(cognee=cognee, user_id=user)
    nodes = await agent.run()
    return {"ingested": len(nodes)}


@router.post("/surface")
async def surface_run(claims: dict | None = Depends(require_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    return await SurfaceAgent(cognee=cognee).run()


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest, claims: dict | None = Depends(optional_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    return await QueryAgent(cognee=cognee).run(req.question)


@router.get("/graph", response_model=GraphResponse)
async def get_graph(claims: dict | None = Depends(optional_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    nodes, edges = await cognee.get_graph()
    return GraphResponse(nodes=nodes, edges=edges)


@router.get("/stats", response_model=MemoryStats)
async def memory_stats(claims: dict | None = Depends(optional_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    return await cognee.stats()


@router.post("/forget")
async def forget(older_than_days: int = 30, claims: dict | None = Depends(require_auth)):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    stale = await cognee.forget(older_than_days=older_than_days)
    return {"forgotten": len(stale)}


@router.post("/seed")
async def seed(
    repo: str = Query(default="vercel/next.js"),
    limit: int = Query(default=20),
    claims: dict | None = Depends(require_auth),
):
    user = user_id_from_claims(claims)
    cognee = await memory_registry.get(user)
    agent = HarvestAgent(cognee=cognee, user_id=user)
    nodes = await agent.seed_from_repo(repo, limit=limit)
    if not nodes:
        raise HTTPException(status_code=502, detail=f"Failed to seed from {repo}")
    return {"seeded": len(nodes), "repo": repo}


# --- Integration management (per-user credentials) ----------------------

def _require_known(name: str):
    spec = REGISTRY.get(name)
    if spec is None:
        raise HTTPException(status_code=404, detail=f"Integration '{name}' not found")
    return spec


@router.get("/integrations", response_model=IntegrationsResponse)
async def get_integrations(claims: dict | None = Depends(optional_auth)):
    """List every source with this user's connection state and connect fields."""
    user = user_id_from_claims(claims)
    integrations = []
    for name, spec in REGISTRY.items():
        connected = await vault.has(user, name)
        via_env = env_configured(name)
        enabled = await vault.is_enabled(user, name)
        status = (
            IntegrationStatus.configured
            if (connected or via_env)
            else IntegrationStatus.missing
        )
        integrations.append(IntegrationInfo(
            name=name,
            display_name=spec.display_name,
            status=status,
            enabled=enabled,
            mock_mode=settings.mock_mode,
            connected=connected,
            via_env=via_env,
            fields=[IntegrationField(**f.__dict__) for f in spec.fields],
            docs_url=spec.docs_url,
        ))
    return IntegrationsResponse(integrations=integrations)


@router.post("/integrations/{name}/connect", response_model=IntegrationConnectResponse)
async def connect_integration(
    name: str,
    body: IntegrationConnectRequest,
    claims: dict | None = Depends(require_auth),
):
    """Store (encrypted) credentials for this source for the signed-in user."""
    spec = _require_known(name)
    user = user_id_from_claims(claims)

    # Validate required fields are present.
    missing = [
        f.label for f in spec.fields
        if f.required and not (body.secrets.get(f.key) or "").strip()
    ]
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required field(s): {', '.join(missing)}",
        )

    # Keep only recognised keys.
    allowed_keys = {f.key for f in spec.fields}
    secrets = {k: v for k, v in body.secrets.items() if k in allowed_keys}

    await vault.upsert(user, name, secrets)
    await vault.set_enabled(user, name, True)
    return IntegrationConnectResponse(name=name, connected=True)


@router.post("/integrations/{name}/disconnect", response_model=IntegrationConnectResponse)
async def disconnect_integration(name: str, claims: dict | None = Depends(require_auth)):
    _require_known(name)
    user = user_id_from_claims(claims)
    await vault.delete(user, name)
    return IntegrationConnectResponse(name=name, connected=False)


@router.post("/integrations/{name}/toggle", response_model=IntegrationToggleResponse)
async def toggle_integration(name: str, claims: dict | None = Depends(require_auth)):
    _require_known(name)
    user = user_id_from_claims(claims)
    enabled = not await vault.is_enabled(user, name)
    await vault.set_enabled(user, name, enabled)
    return IntegrationToggleResponse(name=name, enabled=enabled)


@router.post("/integrations/{name}/test", response_model=IntegrationTestResponse)
async def test_integration(name: str, claims: dict | None = Depends(require_auth)):
    spec = _require_known(name)
    user = user_id_from_claims(claims)

    secrets = await vault.get_secrets(user, name)
    if not secrets and not env_configured(name):
        return IntegrationTestResponse(
            name=name, success=False,
            message=f"No credentials stored for {spec.display_name}. Connect it first.",
        )

    if settings.mock_mode:
        return IntegrationTestResponse(
            name=name, success=True,
            message=f"Mock mode — {spec.display_name} credentials look valid.",
        )

    # Real mode: actually probe the source with the stored credentials.
    try:
        integration = spec.cls(secrets) if secrets else spec.cls()
        nodes = await integration.fetch()
        return IntegrationTestResponse(
            name=name, success=True,
            message=f"Connected to {spec.display_name} — fetched {len(nodes)} item(s).",
        )
    except Exception as e:
        return IntegrationTestResponse(
            name=name, success=False, message=f"Connection failed: {e}",
        )
