"""Per-user memory registry.

Each user gets their own :class:`CogneeClient` so harvested nodes, the graph,
queries and stats are scoped to whoever is signed in. When auth is disabled
(local dev / tests) everything resolves to a single ``"public"`` partition,
preserving the original single-store behaviour.
"""

from __future__ import annotations

import logging

from app.services.cognee_client import CogneeClient

logger = logging.getLogger("engram.memory")

PUBLIC_USER = "public"


def user_id_from_claims(claims: dict | None) -> str:
    """Resolve the memory partition key from verified JWT claims."""
    if claims and claims.get("sub"):
        return claims["sub"]
    return PUBLIC_USER


class MemoryRegistry:
    def __init__(self) -> None:
        self._by_user: dict[str, CogneeClient] = {}

    async def get(self, user_id: str) -> CogneeClient:
        client = self._by_user.get(user_id)
        if client is None:
            client = CogneeClient()
            await client.initialize()
            self._by_user[user_id] = client
            logger.info("Initialized memory partition for user=%s", user_id)
        return client


registry = MemoryRegistry()
