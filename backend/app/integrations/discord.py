import asyncio
import logging
import time
from collections import defaultdict

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class DiscordIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.discord_token)
        self.api_base = "https://discord.com/api/v10"
        self._rate_limiter = defaultdict(lambda: {"remaining": 50, "reset": 0.0})

    def _headers(self):
        return {"Authorization": f"Bot {self.token}"}

    async def _await_rate_limit(self, route_key: str):
        state = self._rate_limiter[route_key]
        if state["remaining"] == 0:
            wait = state["reset"] - time.time()
            if wait > 0:
                logger.info(f"Discord rate limit: sleeping {wait:.1f}s for {route_key}")
                # Non-blocking sleep so we don't freeze the event loop.
                await asyncio.sleep(wait)

    def _update_rate_limit(self, route_key: str, resp: httpx.Response):
        state = self._rate_limiter[route_key]
        remaining = resp.headers.get("X-RateLimit-Remaining")
        reset_after = resp.headers.get("X-RateLimit-Reset-After")
        if remaining is not None:
            state["remaining"] = int(remaining)
        if reset_after is not None:
            state["reset"] = time.time() + float(reset_after)

    async def fetch(self) -> list[EngramNode]:
        try:
            async with httpx.AsyncClient() as client:
                guilds_resp = await client.get(
                    f"{self.api_base}/users/@me/guilds",
                    headers=self._headers(),
                )
                guilds_resp.raise_for_status()
                guilds = guilds_resp.json()[:3]

                nodes = []
                seen_users = {}

                for guild in guilds:
                    guild_key = f"guild:{guild['id']}"
                    await self._await_rate_limit(guild_key)
                    channels_resp = await client.get(
                        f"{self.api_base}/guilds/{guild['id']}/channels",
                        headers=self._headers(),
                    )
                    channels_resp.raise_for_status()
                    self._update_rate_limit(guild_key, channels_resp)
                    text_channels = [
                        c for c in channels_resp.json()
                        if c["type"] == 0
                    ][:5]

                    for channel in text_channels:
                        chan_key = f"chan:{channel['id']}"
                        await self._await_rate_limit(chan_key)
                        msgs_resp = await client.get(
                            f"{self.api_base}/channels/{channel['id']}/messages?limit=100",
                            headers=self._headers(),
                        )
                        msgs_resp.raise_for_status()
                        self._update_rate_limit(chan_key, msgs_resp)

                        for msg in msgs_resp.json():
                            text = msg.get("content", "")
                            if not text or text.startswith("!"):
                                continue

                            lower = text.lower()
                            node_type = NodeType.decision
                            if any(kw in lower for kw in ["bug", "crash", "error", "broken", "fail"]):
                                node_type = NodeType.bug
                            elif any(kw in lower for kw in ["fixed", "hotfix", "patch"]):
                                node_type = NodeType.fix
                            elif any(kw in lower for kw in ["feature", "feat", "new:"]) or text.startswith("feat("):
                                node_type = NodeType.feature
                            elif any(kw in lower for kw in ["decided", "decision", "adr", "we decided", "agreed"]):
                                node_type = NodeType.decision

                            author_data = msg.get("author", {})
                            author_id = author_data.get("id", "")
                            author_name = author_data.get("username", "unknown")
                            if author_id and author_id not in seen_users:
                                seen_users[author_id] = author_name
                                nodes.append(EngramNode(
                                    type=NodeType.person,
                                    label=author_name,
                                    summary=f"Discord user in {guild['name']}",
                                    source="discord",
                                    source_url=f"https://discord.com/users/{author_id}",
                                    content={
                                        "guild": guild["name"],
                                        "author_id": author_id,
                                    },
                                    tags=[guild["name"], "discord-user"],
                                ))

                            nodes.append(EngramNode(
                                type=node_type,
                                label=text[:80],
                                summary=text[:300],
                                source="discord",
                                source_url=f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['id']}",
                                content={
                                    "guild": guild["name"],
                                    "channel": channel["name"],
                                    "author": author_name,
                                    "message_id": msg["id"],
                                },
                                tags=[guild["name"], channel["name"]],
                            ))

            logger.info(f"Discord: fetched {len(nodes)} items from {len(guilds)} guilds")
            return nodes
        except Exception as e:
            logger.error(f"Discord integration failed: {e}")
            return []
