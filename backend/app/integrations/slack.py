import logging

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class SlackIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.slack_token)

    async def fetch(self) -> list[EngramNode]:
        try:
            from slack_sdk import WebClient
            client = WebClient(token=self.token)
            nodes = []

            for channel_response in client.conversations_list(types="public_channel", limit=10):
                for channel in channel_response["channels"]:
                    history = client.conversations_history(channel=channel["id"], limit=20)
                    for msg in history["messages"]:
                        text = msg.get("text", "")
                        if not text or text.startswith("!"):
                            continue

                        node_type = NodeType.bug if any(kw in text.lower() for kw in ["bug", "crash", "error", "broken"]) else NodeType.decision

                        nodes.append(EngramNode(
                            type=node_type,
                            label=text[:80],
                            summary=text[:300],
                            source="slack",
                            source_url=f"https://slack.com/archives/{channel['id']}/{msg['ts']}",
                            content={"channel": channel["name"], "user": msg.get("user", ""), "ts": msg["ts"]},
                            tags=[channel["name"]],
                        ))

            logger.info(f"Slack: fetched {len(nodes)} messages")
            return nodes
        except Exception as e:
            logger.error(f"Slack integration failed: {e}")
            return []
