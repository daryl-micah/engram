import logging
from datetime import datetime

from app.agents.base import BaseAgent
from app.config import settings
from app.integrations.github import GitHubIntegration
from app.integrations.slack import SlackIntegration
from app.integrations.notion import NotionIntegration
from app.integrations.discord import DiscordIntegration
from app.integrations.gitlab import GitLabIntegration
from app.integrations.sentry import SentryIntegration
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
            if settings.discord_token:
                self.integrations.append(DiscordIntegration())
            if settings.gitlab_token:
                self.integrations.append(GitLabIntegration())
            if settings.sentry_token:
                self.integrations.append(SentryIntegration())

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

    async def seed_from_repo(self, repo_full_name: str, limit: int = 30) -> list[EngramNode]:
        try:
            from github import Github
            g = Github()
            repo = g.get_repo(repo_full_name)
            nodes = []

            for issue in repo.get_issues(state="all", sort="created", direction="desc")[:limit]:
                node_type = NodeType.bug if any(lb.name.lower() == "bug" for lb in issue.labels) \
                    else NodeType.feature
                nodes.append(EngramNode(
                    type=node_type,
                    label=issue.title,
                    summary=(issue.body or "")[:300],
                    source="github",
                    source_url=issue.html_url,
                    content={"repo": repo_full_name, "state": issue.state, "number": issue.number},
                    created_at=issue.created_at,
                    tags=[lb.name for lb in issue.labels] if issue.labels else [],
                ))

            for pr in repo.get_pulls(state="all", sort="created", direction="desc")[:limit]:
                is_fix = "fix" in (pr.title or "").lower() or pr.title.lower().startswith("fix")
                node_type = NodeType.fix if is_fix else NodeType.feature
                nodes.append(EngramNode(
                    type=node_type,
                    label=pr.title,
                    summary=(pr.body or "")[:300],
                    source="github",
                    source_url=pr.html_url,
                    content={"repo": repo_full_name, "state": pr.state, "number": pr.number, "author": pr.user.login if pr.user else ""},
                    created_at=pr.created_at,
                    tags=[lb.name for lb in pr.labels] if pr.labels else [],
                ))

            for node in nodes:
                await self.cognee.remember(node)

            logger.info(f"Seeded {len(nodes)} nodes from {repo_full_name}")
            return nodes
        except Exception as e:
            logger.error(f"seed_from_repo failed for {repo_full_name}: {e}")
            return []
