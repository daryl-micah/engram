"""Tests for the per-user integration connect/disconnect flow.

conftest disables auth, so these run against the shared "public" partition —
enough to exercise the vault-backed connect/status/disconnect behaviour and the
field-schema surface. Auth enforcement is covered in test_auth.py.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.config import settings
from app.services.credential_vault import vault


@pytest.fixture
async def client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture(autouse=True)
async def clean_public_vault():
    # Ensure a clean slate for the shared partition around each test.
    for name in list(await vault.list_names("public")):
        await vault.delete("public", name)
    yield
    for name in list(await vault.list_names("public")):
        await vault.delete("public", name)


def _find(integrations, name):
    return next(i for i in integrations if i["name"] == name)


async def test_integrations_expose_connect_fields(client):
    data = (await client.get("/api/integrations")).json()["integrations"]
    gh = _find(data, "github")
    assert gh["connected"] is False
    assert [f["key"] for f in gh["fields"]] == ["token"]

    jira = _find(data, "jira")
    assert {f["key"] for f in jira["fields"]} == {"url", "email", "token"}


async def test_connect_then_shows_connected(client):
    r = await client.post("/api/integrations/github/connect", json={"secrets": {"token": "ghp_secret"}})
    assert r.status_code == 200
    assert r.json() == {"name": "github", "connected": True}

    data = (await client.get("/api/integrations")).json()["integrations"]
    gh = _find(data, "github")
    assert gh["connected"] is True
    assert gh["status"] == "configured"

    # Secret is stored encrypted, never returned in the API surface.
    assert "ghp_secret" not in str(data)


async def test_connect_validates_required_fields(client):
    # jira requires url, email, token — supplying only url is a 422.
    r = await client.post("/api/integrations/jira/connect", json={"secrets": {"url": "https://x.atlassian.net"}})
    assert r.status_code == 422


async def test_disconnect_clears_connection(client):
    await client.post("/api/integrations/github/connect", json={"secrets": {"token": "ghp_secret"}})
    r = await client.post("/api/integrations/github/disconnect")
    assert r.json() == {"name": "github", "connected": False}

    data = (await client.get("/api/integrations")).json()["integrations"]
    assert _find(data, "github")["connected"] is False


async def test_connect_unknown_integration_404(client):
    r = await client.post("/api/integrations/nope/connect", json={"secrets": {"token": "x"}})
    assert r.status_code == 404


async def test_toggle_flips_enabled(client):
    await client.post("/api/integrations/github/connect", json={"secrets": {"token": "ghp_secret"}})
    r = await client.post("/api/integrations/github/toggle")
    assert r.json() == {"name": "github", "enabled": False}
    r = await client.post("/api/integrations/github/toggle")
    assert r.json() == {"name": "github", "enabled": True}


async def test_stored_secret_is_encrypted_at_rest(client):
    await client.post("/api/integrations/github/connect", json={"secrets": {"token": "ghp_topsecret"}})
    # The raw blob in the vault must not contain the plaintext token.
    blob = vault._store["public"]["github"]
    assert b"ghp_topsecret" not in blob
    # But it decrypts back correctly.
    assert (await vault.get_secrets("public", "github"))["token"] == "ghp_topsecret"


class TestConnectRequiresAuth:
    @pytest.fixture
    def auth_on(self, monkeypatch):
        monkeypatch.setattr(settings, "auth_enabled", True)
        monkeypatch.setattr(settings, "clerk_issuer", "https://example.clerk.accounts.dev")

    async def test_connect_401_without_token(self, auth_on, client):
        r = await client.post(
            "/api/integrations/github/connect", json={"secrets": {"token": "x"}}
        )
        assert r.status_code == 401

    async def test_disconnect_401_without_token(self, auth_on, client):
        r = await client.post("/api/integrations/github/disconnect")
        assert r.status_code == 401
