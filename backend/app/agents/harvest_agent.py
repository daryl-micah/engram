import logging
from datetime import datetime

from app.agents.base import BaseAgent
from app.config import settings
from app.integrations.github import GitHubIntegration
from app.integrations.slack import SlackIntegration
from app.integrations.notion import NotionIntegration
from app.models.nodes import EngramNode, NodeType
from app.services.cognee_client import CogneeClient

logger = logging.getLogger(__name__)


class HarvestAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.cognee = CogneeClient()
        self.integrations = []

        if self.mock_mode:
            logger.info("MOCK mode: HarvestAgent will use seed data")
        else:
            if settings.github_token:
                self.integrations.append(GitHubIntegration())
            if settings.slack_token:
                self.integrations.append(SlackIntegration())
            if settings.notion_token:
                self.integrations.append(NotionIntegration())

    async def run(self) -> list[EngramNode]:
        if self.mock_mode:
            return await self._seed_mock_data()

        all_nodes = []
        for integration in self.integrations:
            try:
                nodes = await integration.fetch()
                for node in nodes:
                    await self.cognee.remember(node)
                all_nodes.extend(nodes)
            except Exception as e:
                logger.error(f"Harvest failed for {integration.__class__.__name__}: {e}")
        return all_nodes

    async def _seed_mock_data(self) -> list[EngramNode]:
        now = datetime.utcnow()
        mock_nodes = [
            EngramNode(
                type=NodeType.decision,
                label="Adopt React Server Components",
                summary="Team decided to migrate to React Server Components for data fetching",
                source="github",
                source_url="https://github.com/org/repo/issues/42",
                content={"pr": "#142", "author": "alice"},
                created_at=now,
                tags=["architecture", "react"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Memory leak in WebSocket handler",
                summary="Connections not cleaned up on disconnect causing OOM after 10k users",
                source="slack",
                source_url="https://slack.com/archives/C0123",
                content={"severity": "critical", "reported_by": "bob"},
                created_at=now,
                tags=["websocket", "performance"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="Add cleanup goroutine for stale WebSocket connections",
                summary="Introduced a ticker-based cleanup loop that closes idle connections every 30s",
                source="github",
                source_url="https://github.com/org/repo/pull/156",
                content={"pr": "#156", "author": "carol"},
                created_at=now,
                tags=["websocket", "fix"],
            ),
            EngramNode(
                type=NodeType.convention,
                label="Always use 'pr-' prefix for feature branches",
                summary="Branches should follow 'pr-<issue-number>-<kebab-description>' format",
                source="notion",
                source_url="https://notion.so/page/abc123",
                content={"page": "Engineering Wiki", "author": "dave"},
                created_at=now,
                tags=["git", "convention"],
            ),
            EngramNode(
                type=NodeType.person,
                label="Alice (Platform Team)",
                summary="Senior engineer, expert in Rust and distributed systems",
                source="slack",
                source_url="https://slack.com/team/U123",
                content={"role": "Senior Engineer", "team": "Platform"},
                created_at=now,
                tags=["expertise", "rust"],
            ),
            EngramNode(
                type=NodeType.feature,
                label="Real-time collaboration cursors",
                summary="Multi-user cursor presence using WebSocket broadcast",
                source="github",
                source_url="https://github.com/org/repo/issues/89",
                content={"epic": "Collaboration Suite", "milestone": "v2.0"},
                created_at=now,
                tags=["realtime", "collaboration"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Race condition on concurrent doc saves",
                summary="Two editors saving simultaneously causes last-write-wins data loss",
                source="github",
                source_url="https://github.com/org/repo/issues/201",
                content={"severity": "high", "reported_by": "carol"},
                created_at=now,
                tags=["concurrency", "data-loss"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="CRDT-based merge for collaborative editing",
                summary="Replaced LWW with CRDT merge strategy using Yjs",
                source="github",
                source_url="https://github.com/org/repo/pull/210",
                content={"pr": "#210", "author": "alice"},
                created_at=now,
                tags=["crdt", "collaboration"],
            ),
        ]

        for node in mock_nodes:
            await self.cognee.remember(node)

        logger.info(f"Seeded {len(mock_nodes)} mock memory nodes")
        return mock_nodes
