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
from app.integrations.linear import LinearIntegration
from app.integrations.jira import JiraIntegration
from app.integrations.google_docs import GoogleDocsIntegration
from app.integrations.datadog import DatadogIntegration
from app.integrations.confluence import ConfluenceIntegration
from app.models.nodes import EngramNode, NodeType
from app.services.cognee_client import CogneeClient

logger = logging.getLogger(__name__)


class HarvestAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.cognee = CogneeClient()
        self.integrations = []

        # Parse disabled integrations list
        disabled = settings.disabled_integrations.split(",")
        disabled = [d.strip().lower() for d in disabled if d.strip()]

        if self.mock_mode:
            logger.info("MOCK mode: HarvestAgent will use seed data")
        else:
            if settings.github_token and "github" not in disabled:
                self.integrations.append(GitHubIntegration())
            if settings.slack_token and "slack" not in disabled:
                self.integrations.append(SlackIntegration())
            if settings.notion_token and "notion" not in disabled:
                self.integrations.append(NotionIntegration())
            if settings.discord_token and "discord" not in disabled:
                self.integrations.append(DiscordIntegration())
            if settings.gitlab_token and "gitlab" not in disabled:
                self.integrations.append(GitLabIntegration())
            if settings.sentry_token and "sentry" not in disabled:
                self.integrations.append(SentryIntegration())
            if settings.linear_api_key and "linear" not in disabled:
                self.integrations.append(LinearIntegration())
            if settings.jira_token and "jira" not in disabled:
                self.integrations.append(JiraIntegration())
            if settings.google_docs_credentials_path and "google_docs" not in disabled:
                self.integrations.append(GoogleDocsIntegration())
            if settings.datadog_api_key and "datadog" not in disabled:
                self.integrations.append(DatadogIntegration())
            if settings.confluence_token and "confluence" not in disabled:
                self.integrations.append(ConfluenceIntegration())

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
            # Discord mock nodes
            EngramNode(
                type=NodeType.decision,
                label="Decided to adopt Kubernetes for staging env",
                summary="We agreed to move staging to K8s to match production",
                source="discord",
                source_url="https://discord.com/channels/guild-a/chan-a/msg1",
                content={"guild": "Engineering", "channel": "infra", "author": "bob"},
                created_at=now,
                tags=["Engineering", "infra", "kubernetes"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Error on checkout flow — 500 on payment processing",
                summary="Users getting 500 errors in prod on the payment gateway",
                source="discord",
                source_url="https://discord.com/channels/guild-a/chan-b/msg2",
                content={"guild": "Engineering", "channel": "alerts", "author": "carol"},
                created_at=now,
                tags=["Engineering", "alerts", "bug"],
            ),
            EngramNode(
                type=NodeType.person,
                label="bob",
                summary="Discord user in Engineering",
                source="discord",
                source_url="https://discord.com/users/user-bob",
                content={"guild": "Engineering", "author_id": "user-bob"},
                created_at=now,
                tags=["Engineering", "discord-user"],
            ),
            EngramNode(
                type=NodeType.person,
                label="carol",
                summary="Discord user in Engineering",
                source="discord",
                source_url="https://discord.com/users/user-carol",
                content={"guild": "Engineering", "author_id": "user-carol"},
                created_at=now,
                tags=["Engineering", "discord-user"],
            ),
            # GitLab mock nodes
            EngramNode(
                type=NodeType.bug,
                label="GitLab: Pipeline stuck on 'pending' for ARM runners",
                summary="GitLab CI jobs for ARM architecture never start",
                source="gitlab",
                source_url="https://gitlab.com/org/repo/-/issues/42",
                content={"project": "org/repo", "state": "opened", "number": 42},
                created_at=now,
                tags=["ci", "arm"],
            ),
            EngramNode(
                type=NodeType.feature,
                label="GitLab: Add OpenTelemetry tracing to API middleware",
                summary="Distributed tracing support for the API layer",
                source="gitlab",
                source_url="https://gitlab.com/org/repo/-/merge_requests/99",
                content={"project": "org/repo", "state": "merged", "number": 99, "author": "dave"},
                created_at=now,
                tags=["observability", "opentelemetry"],
            ),
            EngramNode(
                type=NodeType.person,
                label="dave",
                summary="GitLab MR author on org/repo",
                source="gitlab",
                source_url="https://gitlab.com/dave",
                content={"project": "org/repo"},
                created_at=now,
                tags=["org/repo", "gitlab-user"],
            ),
            # Sentry mock nodes
            EngramNode(
                type=NodeType.bug,
                label="Sentry: TypeError: Cannot read property 'length' of undefined",
                summary="TypeError in user profiles — 1500 occurrences | last seen: 2026-07-04",
                source="sentry",
                source_url="https://sentry.io/organizations/engram/issues/1/",
                content={
                    "issue_id": "1", "level": "error", "count": 1500,
                    "project": "web-app", "org": "engram", "status": "resolved",
                    "is_resolved": True,
                },
                created_at=now,
                tags=["error", "web-app", "sentry"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="Fix: TypeError: Cannot read property 'length' of undefined",
                summary="Resolved in Sentry — 1500 occurrences | last seen: 2026-07-04",
                source="sentry",
                source_url="https://sentry.io/organizations/engram/issues/1/",
                content={
                    "issue_id": "1", "project": "web-app", "org": "engram",
                    "resolved_issue": "TypeError: Cannot read property 'length' of undefined",
                },
                created_at=now,
                tags=["resolved", "web-app", "sentry"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Sentry: ValueError: invalid literal for int()",
                summary="ValueError in order processing — 823 occurrences | last seen: 2026-07-03",
                source="sentry",
                source_url="https://sentry.io/organizations/engram/issues/2/",
                content={
                    "issue_id": "2", "level": "fatal", "count": 823,
                    "project": "web-app", "org": "engram", "status": "unresolved",
                    "is_resolved": False,
                },
                created_at=now,
                tags=["fatal", "web-app", "sentry"],
            ),
            # Linear mock nodes
            EngramNode(
                type=NodeType.feature,
                label="Linear: Add dark mode to dashboard",
                summary="Users have requested dark mode support for the analytics dashboard",
                source="linear",
                source_url="https://linear.app/engram/issue/ENG-123",
                content={"team": "Engram", "issue_id": "ENG-123", "state": "In Progress", "completed": False},
                created_at=now,
                tags=["ENG", "frontend", "ux"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Linear: Login redirect loop on Safari",
                summary="Safari users stuck in redirect loop after SSO login",
                source="linear",
                source_url="https://linear.app/engram/issue/ENG-456",
                content={"team": "Engram", "issue_id": "ENG-456", "state": "Todo", "completed": False},
                created_at=now,
                tags=["ENG", "bug", "auth"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="Linear: Fix login redirect loop on Safari",
                summary="Fixed SSO cookie handling for Safari — added SameSite=None",
                source="linear",
                source_url="https://linear.app/engram/issue/ENG-789",
                content={"team": "Engram", "issue_id": "ENG-789", "state": "Done", "completed": True},
                created_at=now,
                tags=["ENG", "fix", "auth"],
            ),
            EngramNode(
                type=NodeType.person,
                label="alice",
                summary="Linear user on Engram",
                source="linear",
                source_url="",
                content={"user_id": "user-alice", "team": "Engram"},
                created_at=now,
                tags=["ENG", "linear-user"],
            ),
            EngramNode(
                type=NodeType.decision,
                label="Linear: Migrate frontend to Next.js 14",
                summary="Decision to upgrade from Next.js 12 to 14 for the dashboard",
                source="linear",
                source_url="https://linear.app/engram/issue/ENG-101",
                content={"team": "Engram", "issue_id": "ENG-101", "state": "Canceled", "completed": True},
                created_at=now,
                tags=["ENG", "decision", "architecture"],
            ),
            # Jira mock nodes
            EngramNode(
                type=NodeType.bug,
                label="Jira: Payment API returns 502 on high load",
                summary="Payment gateway timeout under concurrent requests",
                source="jira",
                source_url="https://engram.atlassian.net/browse/PAY-42",
                content={"project": "PAY", "issue_key": "PAY-42", "issue_type": "Bug", "status": "Open"},
                created_at=now,
                tags=["PAY", "bug", "performance"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="Jira: Fix payment API 502 with connection pooling",
                summary="Increased HTTP connection pool size and added retry logic",
                source="jira",
                source_url="https://engram.atlassian.net/browse/PAY-99",
                content={"project": "PAY", "issue_key": "PAY-99", "issue_type": "Bug", "status": "Done"},
                created_at=now,
                tags=["PAY", "fix", "performance"],
            ),
            EngramNode(
                type=NodeType.feature,
                label="Jira: Add webhook support for order events",
                summary="Allow third-party integrations to subscribe to order lifecycle events",
                source="jira",
                source_url="https://engram.atlassian.net/browse/PAY-77",
                content={"project": "PAY", "issue_key": "PAY-77", "issue_type": "Story", "status": "In Progress"},
                created_at=now,
                tags=["PAY", "feature", "webhooks"],
            ),
            EngramNode(
                type=NodeType.decision,
                label="Jira: Adopt event-driven architecture for notifications",
                summary="Epic: move from polling to event-driven notification system",
                source="jira",
                source_url="https://engram.atlassian.net/browse/NOTIF-1",
                content={"project": "NOTIF", "issue_key": "NOTIF-1", "issue_type": "Epic", "status": "In Progress"},
                created_at=now,
                tags=["NOTIF", "decision", "architecture"],
            ),
            EngramNode(
                type=NodeType.person,
                label="carol",
                summary="Jira assignee on PAY",
                source="jira",
                source_url="https://engram.atlassian.net/jira/people/user-carol",
                content={"account_id": "user-carol", "project": "PAY"},
                created_at=now,
                tags=["PAY", "jira-user"],
            ),
            # Google Docs mock nodes
            EngramNode(
                type=NodeType.decision,
                label="Google Docs: RFC — Microservices Migration Strategy",
                summary="Proposal to migrate from monolith to microservices with event-driven communication",
                source="google_docs",
                source_url="https://docs.google.com/document/d/rfc123",
                content={"doc_id": "rfc123", "modified_time": "2026-06-15T10:00:00Z"},
                created_at=now,
                tags=["rfc_microservices"],
            ),
            EngramNode(
                type=NodeType.feature,
                label="Google Docs: Design Doc — Real-time Sync Engine",
                summary="Technical design for a CRDT-based real-time sync engine | Goals: <100ms latency",
                source="google_docs",
                source_url="https://docs.google.com/document/d/design456",
                content={"doc_id": "design456", "modified_time": "2026-06-20T14:30:00Z"},
                created_at=now,
                tags=["design_real_time_sync"],
            ),
            EngramNode(
                type=NodeType.convention,
                label="Google Docs: Coding Standards & Style Guide",
                summary="Python: follow Black + ruff | TypeScript: follow eslint-config-airbnb",
                source="google_docs",
                source_url="https://docs.google.com/document/d/style789",
                content={"doc_id": "style789", "modified_time": "2026-05-01T09:00:00Z"},
                created_at=now,
                tags=["coding_standards"],
            ),
            EngramNode(
                type=NodeType.decision,
                label="Google Docs: ADR-001 — Use PostgreSQL over CockroachDB",
                summary="Decision: stick with PostgreSQL for simplicity | Trade-offs: no multi-region yet",
                source="google_docs",
                source_url="https://docs.google.com/document/d/adr001",
                content={"doc_id": "adr001", "modified_time": "2026-04-10T16:00:00Z"},
                created_at=now,
                tags=["adr_001"],
            ),
            EngramNode(
                type=NodeType.person,
                label="eve",
                summary="Google Docs author on RFC — Microservices Migration Strategy",
                source="google_docs",
                source_url="",
                content={"email": "eve@engram.dev"},
                created_at=now,
                tags=["google-docs"],
            ),
            # Datadog mock nodes
            EngramNode(
                type=NodeType.convention,
                label="Datadog Monitor: API Error Rate > 1%",
                summary="Production API error rate threshold — page if > 1% for 5 minutes",
                source="datadog",
                source_url="https://app.datadoghq.com/monitors/1001",
                content={"monitor_id": 1001, "type": "metric alert", "query": "avg:nginx.http.errors{*} > 1", "state": "OK", "tags": ["production", "api"]},
                created_at=now,
                tags=["production", "api", "datadog-monitor"],
            ),
            EngramNode(
                type=NodeType.convention,
                label="Datadog Monitor: P99 Latency > 500ms",
                summary="Page if API P99 latency exceeds 500ms over 5-minute window",
                source="datadog",
                source_url="https://app.datadoghq.com/monitors/1002",
                content={"monitor_id": 1002, "type": "metric alert", "query": "avg:api.latency.p99{*} > 500", "state": "Alert", "tags": ["production", "api"]},
                created_at=now,
                tags=["production", "api", "datadog-monitor"],
            ),
            EngramNode(
                type=NodeType.convention,
                label="Datadog SLO: API Availability 99.9%",
                summary="Target: 99.9% — API uptime SLO over 30-day rolling window",
                source="datadog",
                source_url="https://app.datadoghq.com/slo/2001",
                content={"slo_id": 2001, "target": 0.999, "timeframe": "30d", "tags": ["api"]},
                created_at=now,
                tags=["api", "datadog-slo"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Datadog Incident: Payment Service Degraded",
                summary="Payment processing latency spike due to DB connection pool exhaustion",
                source="datadog",
                source_url="https://app.datadoghq.com/incidents/3001",
                content={"incident_id": 3001, "status": "resolved", "severity": "SEV-2", "detected": "2026-07-01T14:00:00Z", "is_resolved": True},
                created_at=now,
                tags=["resolved", "SEV-2", "datadog-incident"],
            ),
            EngramNode(
                type=NodeType.fix,
                label="Fix: Payment Service Degraded",
                summary="Resolved in Datadog: Payment Service Degraded — increased DB pool from 20 to 100",
                source="datadog",
                source_url="https://app.datadoghq.com/incidents/3001",
                content={"incident_id": 3001, "resolved_incident": "Payment Service Degraded"},
                created_at=now,
                tags=["resolved", "datadog-incident"],
            ),
            EngramNode(
                type=NodeType.bug,
                label="Datadog Incident: CDN Certificate Expired",
                summary="Edge certificate expired causing TLS handshake failures across regions",
                source="datadog",
                source_url="https://app.datadoghq.com/incidents/3002",
                content={"incident_id": 3002, "status": "active", "severity": "SEV-3", "detected": "2026-07-04T08:30:00Z", "is_resolved": False},
                created_at=now,
                tags=["active", "SEV-3", "datadog-incident"],
            ),
            # Confluence mock nodes
            EngramNode(
                type=NodeType.decision,
                label="Confluence: ADR-002 — Adopt Event Sourcing for Order Service",
                summary="Decision to use Event Sourcing pattern for order lifecycle | Chosen over simple CRUD",
                source="confluence",
                source_url="https://engram.atlassian.net/wiki/spaces/ENG/pages/101",
                content={"page_id": "101", "space": "ENG", "version": 3, "author": "alice"},
                created_at=now,
                tags=["eng", "confluence"],
            ),
            EngramNode(
                type=NodeType.feature,
                label="Confluence: Design Doc — Real-time Collaborative Editor",
                summary="Technical design for CRDT-based collaborative editing | Key decision: Yjs over Automerge",
                source="confluence",
                source_url="https://engram.atlassian.net/wiki/spaces/ENG/pages/102",
                content={"page_id": "102", "space": "ENG", "version": 5, "author": "bob"},
                created_at=now,
                tags=["eng", "confluence"],
            ),
            EngramNode(
                type=NodeType.decision,
                label="Confluence: RFC — Migrate CI/CD to GitHub Actions",
                summary="Proposal to migrate from Jenkins to GitHub Actions | Cost savings: ~$500/month",
                source="confluence",
                source_url="https://engram.atlassian.net/wiki/spaces/OPS/pages/201",
                content={"page_id": "201", "space": "OPS", "version": 2, "author": "carol"},
                created_at=now,
                tags=["ops", "confluence"],
            ),
            EngramNode(
                type=NodeType.convention,
                label="Confluence: Engineering Coding Standards",
                summary="Python: Black + ruff, 88 chars | TypeScript: ESLint + Prettier, 100 chars",
                source="confluence",
                source_url="https://engram.atlassian.net/wiki/spaces/ENG/pages/103",
                content={"page_id": "103", "space": "ENG", "version": 12, "author": "dave"},
                created_at=now,
                tags=["eng", "confluence"],
            ),
            EngramNode(
                type=NodeType.person,
                label="alice (alice@engram.dev)",
                summary="Confluence author on ADR-002",
                source="confluence",
                source_url="",
                content={"email": "alice@engram.dev", "display_name": "alice"},
                created_at=now,
                tags=["confluence-user"],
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
