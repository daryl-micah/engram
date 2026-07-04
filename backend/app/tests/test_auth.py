"""Auth enforcement tests for state-changing endpoints.

conftest disables auth globally (AUTH_ENABLED=false) so the functional route
tests can run without a Clerk token. Here we flip it back on per-test to prove
the guard actually rejects unauthenticated callers and leaves reads open.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.config import settings


@pytest.fixture
def auth_on(monkeypatch):
    monkeypatch.setattr(settings, "auth_enabled", True)
    monkeypatch.setattr(settings, "clerk_issuer", "https://example.clerk.accounts.dev")
    yield


@pytest.fixture
async def client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


PROTECTED = [
    ("post", "/api/ingest"),
    ("post", "/api/surface"),
    ("post", "/api/forget"),
    ("post", "/api/seed?repo=org/repo&limit=5"),
    ("post", "/api/integrations/github/toggle"),
    ("post", "/api/integrations/github/test"),
]


@pytest.mark.parametrize("method,path", PROTECTED)
async def test_protected_requires_token(auth_on, client, method, path):
    resp = await getattr(client, method)(path)
    assert resp.status_code == 401
    assert resp.headers.get("www-authenticate") == "Bearer"


@pytest.mark.parametrize("method,path", PROTECTED)
async def test_protected_rejects_garbage_token(auth_on, client, method, path):
    resp = await getattr(client, method)(
        path, headers={"Authorization": "Bearer not-a-real-jwt"}
    )
    assert resp.status_code == 401


async def test_public_reads_stay_open(auth_on, client):
    assert (await client.get("/api/graph")).status_code == 200
    assert (await client.get("/api/stats")).status_code == 200
    assert (await client.get("/api/integrations")).status_code == 200


async def test_query_stays_public(auth_on, client):
    # /query is not a mutation and is intentionally left unauthenticated.
    resp = await client.post("/api/query", json={"question": "hi"})
    assert resp.status_code == 200
