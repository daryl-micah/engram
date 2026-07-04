import pytest
from datetime import datetime, timedelta

from app.services.cognee_client import CogneeClient
from app.models.nodes import EngramNode, NodeType


@pytest.fixture
async def client():
    c = CogneeClient()
    await c.initialize()
    return c


@pytest.fixture
async def seeded_client(client: CogneeClient, sample_nodes: list[EngramNode]):
    for node in sample_nodes:
        await client.remember(node)
    return client


class TestRemember:
    async def test_remember_assigns_id(self, client: CogneeClient):
        node = EngramNode(type=NodeType.bug, label="test", summary="desc", source="src", source_url="url")
        nid = await client.remember(node)
        assert nid is not None
        assert nid.startswith("Bug-")

    async def test_remember_stores_node(self, client: CogneeClient, sample_nodes: list[EngramNode]):
        nid = await client.remember(sample_nodes[0])
        nodes, _ = await client.get_graph()
        ids = [n.id for n in nodes]
        assert nid in ids


class TestRecall:
    async def test_recall_all(self, seeded_client: CogneeClient):
        nodes = await seeded_client.recall()
        assert len(nodes) == 3

    async def test_recall_by_type(self, seeded_client: CogneeClient):
        nodes = await seeded_client.recall(node_type="Bug")
        assert len(nodes) == 1
        assert nodes[0].type == NodeType.bug

    async def test_recall_by_query(self, seeded_client: CogneeClient):
        nodes = await seeded_client.recall(query="memory")
        assert len(nodes) == 2
        assert all("memory" in n.label.lower() for n in nodes)

    async def test_recall_by_age(self, seeded_client: CogneeClient):
        nodes = await seeded_client.recall(max_age_days=1)
        assert len(nodes) == 3

    async def test_recall_old_filter(self, seeded_client: CogneeClient):
        old_node = EngramNode(
            type=NodeType.decision,
            label="Old decision",
            summary="Made long ago",
            source="src",
            source_url="url",
            created_at=datetime.utcnow() - timedelta(days=100),
        )
        await seeded_client.remember(old_node)
        nodes = await seeded_client.recall(max_age_days=30)
        assert len(nodes) == 3

    async def test_recall_no_match(self, seeded_client: CogneeClient):
        nodes = await seeded_client.recall(query="xyznonexistent")
        assert len(nodes) == 0


class TestImprove:
    async def test_improve_adds_edge(self, seeded_client: CogneeClient):
        nodes, _ = await seeded_client.get_graph()
        await seeded_client.improve(source_id=nodes[0].id, target_id=nodes[1].id, relationship="resolved_by", weight=0.9)
        _, edges = await seeded_client.get_graph()
        assert len(edges) == 1
        assert edges[0].relationship == "resolved_by"
        assert edges[0].weight == 0.9


class TestForget:
    async def test_forget_removes_stale(self, client: CogneeClient):
        old = EngramNode(
            type=NodeType.bug, label="old", summary="old bug", source="src", source_url="url",
            created_at=datetime.utcnow() - timedelta(days=100),
        )
        new = EngramNode(
            type=NodeType.fix, label="new", summary="new fix", source="src", source_url="url",
            created_at=datetime.utcnow(),
        )
        await client.remember(old)
        await client.remember(new)
        stale_ids = await client.forget(older_than_days=30)
        assert len(stale_ids) == 1
        nodes, _ = await client.get_graph()
        assert len(nodes) == 1
        assert nodes[0].label == "new"


class TestMergeDuplicates:
    async def test_merge_duplicates(self, client: CogneeClient):
        a = EngramNode(type=NodeType.bug, label="Duplicate Bug", summary="first", source="src", source_url="url1")
        b = EngramNode(type=NodeType.bug, label="Duplicate Bug", summary="second", source="src", source_url="url2")
        await client.remember(a)
        await client.remember(b)
        await client.merge_duplicates()
        nodes, edges = await client.get_graph()
        assert len(nodes) == 1
        assert any(e.relationship == "duplicate_of" for e in edges)

    async def test_no_duplicates(self, seeded_client: CogneeClient):
        await seeded_client.merge_duplicates()
        nodes, _ = await seeded_client.get_graph()
        assert len(nodes) == 3


class TestStats:
    async def test_stats_empty(self, client: CogneeClient):
        s = await client.stats()
        assert s["total_nodes"] == 0
        assert s["total_edges"] == 0

    async def test_stats_with_data(self, seeded_client: CogneeClient):
        s = await seeded_client.stats()
        assert s["total_nodes"] == 3
        assert s["total_edges"] == 0
        assert s["node_counts"]["Bug"] == 1
        assert s["node_counts"]["Fix"] == 1
        assert s["node_counts"]["Feature"] == 1
