import logging

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class DiscordIntegration(BaseIntegration):
    def __init__(self):
        self.token = settings.discord_token
        self.api_base = "https://discord.com/api/v10"

    def _headers(self):
        return {"Authorization": f"Bot {self.token}"}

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
                for guild in guilds:
                    channels_resp = await client.get(
                        f"{self.api_base}/guilds/{guild['id']}/channels",
                        headers=self._headers(),
                    )
                    channels_resp.raise_for_status()
                    text_channels = [
                        c for c in channels_resp.json()
                        if c["type"] == 0
                    ][:5]

                    for channel in text_channels:
                        msgs_resp = await client.get(
                            f"{self.api_base}/channels/{channel['id']}/messages?limit=20",
                            headers=self._headers(),
                        )
                        msgs_resp.raise_for_status()

                        for msg in msgs_resp.json():
                            text = msg.get("content", "")
                            if not text or text.startswith("!"):
                                continue

                            node_type = (
                                NodeType.bug
                                if any(kw in text.lower() for kw in ["bug", "crash", "error", "broken", "fail"])
                                else NodeType.decision
                            )

                            nodes.append(EngramNode(
                                type=node_type,
                                label=text[:80],
                                summary=text[:300],
                                source="discord",
                                source_url=f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['id']}",
                                content={
                                    "guild": guild["name"],
                                    "channel": channel["name"],
                                    "author": msg.get("author", {}).get("username", ""),
                                    "message_id": msg["id"],
                                },
                                tags=[guild["name"], channel["name"]],
                            ))

            logger.info(f"Discord: fetched {len(nodes)} messages from {len(guilds)} guilds")
            return nodes
        except Exception as e:
            logger.error(f"Discord integration failed: {e}")
            return []
