import pytest
from datetime import datetime, timedelta

from app.agents.harvest_agent import HarvestAgent
from app.agents.surface_agent import SurfaceAgent
from app.agents.query_agent import QueryAgent
from app.models.nodes import EngramNode, NodeType


class TestHarvestAgent:
    async def test_mock_mode_seeds_data(self):
        agent = HarvestAgent()
        assert agent.mock_mode is True
        nodes = await agent.run()
        assert len(nodes) == 18
        types = {n.type for n in nodes}
        assert types == {NodeType.decision, NodeType.bug, NodeType.fix, NodeType.convention, NodeType.person, NodeType.feature}

    async def test_mock_mode_stores_in_cognee(self):
        agent = HarvestAgent()
        await agent.run()
        all_nodes, _ = await agent.cognee.get_graph()
        assert len(all_nodes) == 18

    async def test_seed_from_repo_returns_empty_on_failure(self):
        agent = HarvestAgent()
        nodes = await agent.seed_from_repo("this-repo-does-not-exist-12345")
        assert nodes == []


class TestSurfaceAgent:
    async def test_relatedness_shared_tags(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.bug, label="xunique", summary="ydesc", source="src", source_url="url", tags=["parser"])
        b = EngramNode(type=NodeType.fix, label="zunique", summary="wdesc", source="src", source_url="url", tags=["parser"])
        score = agent._relatedness(a, b)
        assert score == 0.15

    async def test_relatedness_shared_keywords(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.bug, label="memory leak in parser", summary="desc", source="src", source_url="url")
        b = EngramNode(type=NodeType.fix, label="fix parser memory leak", summary="desc", source="src", source_url="url")
        score = agent._relatedness(a, b)
        assert score > 0.3

    async def test_relatedness_no_overlap(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.bug, label="alpha", summary="aaa", source="src", source_url="url")
        b = EngramNode(type=NodeType.feature, label="beta", summary="bbb", source="src", source_url="url")
        score = agent._relatedness(a, b)
        assert score == 0.0

    async def test_relatedness_capped(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.bug, label="x y z", summary="x y z", source="src", source_url="url", tags=["x", "y", "z", "w"])
        b = EngramNode(type=NodeType.fix, label="x y z", summary="x y z", source="src", source_url="url", tags=["x", "y", "z", "w"])
        score = agent._relatedness(a, b)
        assert score <= 1.0

    async def test_rel_type_bug_fix(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.bug, label="a", summary="d", source="src", source_url="url")
        b = EngramNode(type=NodeType.fix, label="b", summary="d", source="src", source_url="url")
        assert agent._rel_type(a, b) == "resolved_by"

    async def test_rel_type_fix_bug(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.fix, label="a", summary="d", source="src", source_url="url")
        b = EngramNode(type=NodeType.bug, label="b", summary="d", source="src", source_url="url")
        assert agent._rel_type(a, b) == "resolves"

    async def test_rel_type_default(self):
        agent = SurfaceAgent()
        a = EngramNode(type=NodeType.decision, label="a", summary="d", source="src", source_url="url")
        b = EngramNode(type=NodeType.person, label="b", summary="d", source="src", source_url="url")
        assert agent._rel_type(a, b) == "related_to"

    async def test_run_creates_edges(self):
        agent = SurfaceAgent()
        now = datetime.utcnow()
        nodes = [
            EngramNode(type=NodeType.bug, label="memory leak parser bug", summary="memory leak in parser", source="src", source_url="url", created_at=now, tags=["memory", "parser"]),
            EngramNode(type=NodeType.fix, label="fix parser memory leak", summary="fix for memory leak in parser", source="src", source_url="url", created_at=now, tags=["memory", "parser"]),
        ]
        for n in nodes:
            await agent.cognee.remember(n)

        result = await agent.run(older_than_days=1)
        assert result["merged"] is True
        assert result["nodes_processed"] == 2
        assert result["forgotten"] == 0

        _, edges = await agent.cognee.get_graph()
        assert len(edges) >= 1

    async def test_run_forgets_old(self):
        agent = SurfaceAgent()
        old = EngramNode(
            type=NodeType.bug, label="old bug", summary="desc", source="src", source_url="url",
            created_at=datetime.utcnow() - timedelta(days=100),
        )
        await agent.cognee.remember(old)
        result = await agent.run(older_than_days=30)
        assert result["forgotten"] >= 1


class TestQueryAgent:
    async def test_relevance_label_match(self):
        agent = QueryAgent()
        node = EngramNode(type=NodeType.bug, label="memory leak", summary="desc", source="src", source_url="url")
        assert agent._relevance(node, "memory") == 3.0

    async def test_relevance_summary_match(self):
        agent = QueryAgent()
        node = EngramNode(type=NodeType.bug, label="bug", summary="memory leak in parser", source="src", source_url="url")
        assert agent._relevance(node, "parser") == 2.0

    async def test_relevance_tag_match(self):
        agent = QueryAgent()
        node = EngramNode(type=NodeType.bug, label="bug", summary="desc", source="src", source_url="url", tags=["memory"])
        assert agent._relevance(node, "memory") == 1.5

    async def test_relevance_no_match(self):
        agent = QueryAgent()
        node = EngramNode(type=NodeType.bug, label="bug", summary="desc", source="src", source_url="url", tags=["memory"])
        assert agent._relevance(node, "nonexistent") == 0.0

    async def test_synthesize_empty(self):
        agent = QueryAgent()
        result = agent._synthesize("test", [])
        assert "No relevant memories found" in result

    async def test_synthesize_with_nodes(self):
        agent = QueryAgent()
        node = EngramNode(type=NodeType.bug, label="test", summary="a bug", source="github", source_url="url")
        result = agent._synthesize("what bugs?", [node])
        assert "[Bug]" in result
        assert "test" in result
        assert "github" in result

    async def test_run_returns_top_nodes(self):
        agent = QueryAgent()
        now = datetime.utcnow()
        nodes = [
            EngramNode(type=NodeType.bug, label="memory bug", summary="memory issue", source="src", source_url="url1", created_at=now, tags=["memory"]),
            EngramNode(type=NodeType.fix, label="fixed memory", summary="fix for memory", source="src", source_url="url2", created_at=now, tags=["memory"]),
            EngramNode(type=NodeType.feature, label="streaming", summary="streaming feature", source="src", source_url="url3", created_at=now),
        ]
        for n in nodes:
            await agent.cognee.remember(n)

        result = await agent.run("memory")
        assert len(result.source_nodes) <= 5
        assert "memory" in result.answer.lower()

    async def test_run_no_results(self):
        agent = QueryAgent()
        result = await agent.run("nonexistent query that wont match anything")
        assert "No relevant memories found" in result.answer
        assert result.source_nodes == []
