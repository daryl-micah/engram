import os

os.environ["MOCK_MODE"] = "true"
# Tests exercise the routes directly without a Clerk token; disable auth so the
# protected mutating endpoints remain reachable. The auth path itself is
# covered separately in test_auth.py.
os.environ["AUTH_ENABLED"] = "false"

from typing import AsyncGenerator, Generator
from datetime import datetime

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.models.nodes import EngramNode, NodeType


@pytest.fixture
def sample_nodes() -> list[EngramNode]:
    now = datetime.utcnow()
    return [
        EngramNode(
            type=NodeType.bug,
            label="Memory leak in parser",
            summary="Parser leaks memory on large files",
            source="github",
            source_url="https://github.com/org/repo/issues/1",
            created_at=now,
            tags=["parser", "memory"],
        ),
        EngramNode(
            type=NodeType.fix,
            label="Fix parser memory leak",
            summary="Added buffer pool to reduce allocations",
            source="github",
            source_url="https://github.com/org/repo/pull/2",
            created_at=now,
            tags=["parser", "fix"],
        ),
        EngramNode(
            type=NodeType.feature,
            label="Add streaming parser",
            summary="Streaming parser for large files",
            source="github",
            source_url="https://github.com/org/repo/issues/3",
            created_at=now,
            tags=["parser", "streaming"],
        ),
    ]


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
