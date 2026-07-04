from datetime import datetime

from app.models.nodes import NodeType, EngramNode, EdgeDefinition, GraphResponse, QueryRequest, QueryResponse, MemoryStats


def test_node_type_values():
    assert NodeType.decision == "Decision"
    assert NodeType.bug == "Bug"
    assert NodeType.fix == "Fix"
    assert NodeType.convention == "Convention"
    assert NodeType.person == "Person"
    assert NodeType.feature == "Feature"


def test_engram_node_defaults():
    node = EngramNode(type=NodeType.bug, label="test", summary="desc", source="src", source_url="url")
    assert node.id is None
    assert node.content == {}
    assert node.created_at is None
    assert node.tags == []


def test_engram_node_full():
    now = datetime.utcnow()
    node = EngramNode(
        id="bug-001",
        type=NodeType.bug,
        label="Test Bug",
        summary="A test bug",
        source="github",
        source_url="https://github.com/org/repo/issues/1",
        content={"severity": "high"},
        created_at=now,
        tags=["bug", "test"],
    )
    assert node.id == "bug-001"
    assert node.type == NodeType.bug
    assert node.content["severity"] == "high"


def test_edge_definition():
    edge = EdgeDefinition(source_id="a", target_id="b", relationship="resolves", weight=0.8)
    assert edge.source_id == "a"
    assert edge.target_id == "b"
    assert edge.weight == 0.8


def test_edge_default_weight():
    edge = EdgeDefinition(source_id="a", target_id="b", relationship="related_to")
    assert edge.weight == 1.0


def test_graph_response():
    now = datetime.utcnow()
    nodes = [EngramNode(type=NodeType.bug, label="test", summary="desc", source="src", source_url="url", created_at=now)]
    edges = [EdgeDefinition(source_id="a", target_id="b", relationship="related_to")]
    resp = GraphResponse(nodes=nodes, edges=edges)
    assert len(resp.nodes) == 1
    assert len(resp.edges) == 1
    assert resp.nodes[0].label == "test"


def test_query_request():
    req = QueryRequest(question="what happened?")
    assert req.question == "what happened?"


def test_query_response():
    now = datetime.utcnow()
    nodes = [EngramNode(type=NodeType.bug, label="test", summary="desc", source="src", source_url="url", created_at=now)]
    resp = QueryResponse(answer="nothing", source_nodes=nodes)
    assert resp.answer == "nothing"
    assert len(resp.source_nodes) == 1


def test_memory_stats():
    stats = MemoryStats(total_nodes=10, total_edges=3, node_counts={"Bug": 5, "Fix": 5}, stale_count=2)
    assert stats.total_nodes == 10
    assert stats.node_counts["Bug"] == 5
