import pytest
from httpx import AsyncClient


class TestGraphEndpoint:
    async def test_get_graph_returns_shape(self, async_client: AsyncClient):
        resp = await async_client.get("/api/graph")
        assert resp.status_code == 200
        data = resp.json()
        assert "nodes" in data
        assert "edges" in data
        assert isinstance(data["nodes"], list)
        assert isinstance(data["edges"], list)


class TestIngestEndpoint:
    async def test_ingest_returns_count(self, async_client: AsyncClient):
        resp = await async_client.post("/api/ingest")
        assert resp.status_code == 200
        data = resp.json()
        assert "ingested" in data
        assert isinstance(data["ingested"], int)


class TestSurfaceEndpoint:
    async def test_surface_returns_results(self, async_client: AsyncClient):
        resp = await async_client.post("/api/surface")
        assert resp.status_code == 200
        data = resp.json()
        assert "merged" in data
        assert "forgotten" in data
        assert "nodes_processed" in data


class TestQueryEndpoint:
    async def test_query_returns_answer(self, async_client: AsyncClient):
        resp = await async_client.post("/api/query", json={"question": "test"})
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data
        assert "source_nodes" in data

    async def test_query_empty_question(self, async_client: AsyncClient):
        resp = await async_client.post("/api/query", json={"question": ""})
        assert resp.status_code == 200

    async def test_query_invalid_body(self, async_client: AsyncClient):
        resp = await async_client.post("/api/query", json={})
        assert resp.status_code == 422


class TestStatsEndpoint:
    async def test_stats_returns_counts(self, async_client: AsyncClient):
        resp = await async_client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_nodes" in data
        assert "total_edges" in data
        assert "node_counts" in data
        assert "stale_count" in data


class TestForgetEndpoint:
    async def test_forget_default(self, async_client: AsyncClient):
        resp = await async_client.post("/api/forget")
        assert resp.status_code == 200
        data = resp.json()
        assert "forgotten" in data

    async def test_forget_with_days(self, async_client: AsyncClient):
        resp = await async_client.post("/api/forget?older_than_days=1")
        assert resp.status_code == 200


class TestSeedEndpoint:
    async def test_seed_invalid_repo(self, async_client: AsyncClient):
        resp = await async_client.post("/api/seed?repo=nonexistent/repo&limit=5")
        assert resp.status_code == 502
        data = resp.json()
        assert "detail" in data

    async def test_seed_validates_limit(self, async_client: AsyncClient):
        resp = await async_client.post("/api/seed?repo=org/repo&limit=abc")
        assert resp.status_code == 422
