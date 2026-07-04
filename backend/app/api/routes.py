from fastapi import APIRouter, HTTPException, Query

from app.agents.harvest_agent import HarvestAgent
from app.agents.surface_agent import SurfaceAgent
from app.agents.query_agent import QueryAgent
from app.models.nodes import QueryRequest, QueryResponse, GraphResponse, MemoryStats
from app.services.cognee_client import CogneeClient

router = APIRouter()
cognee = CogneeClient()
harvest = HarvestAgent()
surface = SurfaceAgent()
query_agent = QueryAgent()


@router.post("/ingest")
async def ingest():
    nodes = await harvest.run()
    return {"ingested": len(nodes)}


@router.post("/surface")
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


@router.post("/forget")
async def forget(older_than_days: int = 30):
    stale = await cognee.forget(older_than_days=older_than_days)
    return {"forgotten": len(stale)}


@router.post("/seed")
async def seed(repo: str = Query(default="vercel/next.js"), limit: int = Query(default=20)):
    nodes = await harvest.seed_from_repo(repo, limit=limit)
    if not nodes:
        raise HTTPException(status_code=502, detail=f"Failed to seed from {repo}")
    return {"seeded": len(nodes), "repo": repo}
