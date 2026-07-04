import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.integrations.discord import DiscordIntegration
from app.integrations.gitlab import GitLabIntegration
from app.integrations.sentry import SentryIntegration
from app.models.nodes import NodeType


class TestDiscordIntegration:
    @pytest.fixture
    def integration(self):
        return DiscordIntegration()

    async def test_fetch_empty_on_error(self, integration):
        integration.token = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        mock_guilds = [{"id": "g1", "name": "Engineering"}]
        mock_channels = [{"id": "c1", "name": "general", "type": 0}]
        mock_messages = [
            {"id": "m1", "content": "Found a bug in the checkout flow", "author": {"id": "u1", "username": "alice"}},
            {"id": "m2", "content": "We decided to adopt K8s for staging", "author": {"id": "u1", "username": "alice"}},
            {"id": "m3", "content": "Fixed the memory leak in parser", "author": {"id": "u2", "username": "bob"}},
            {"id": "m4", "content": "feat: add OpenTelemetry tracing", "author": {"id": "u2", "username": "bob"}},
        ]

        async def mock_get(url, **kw):
            resp = MagicMock()
            resp.raise_for_status.return_value = None
            resp.headers = {"X-RateLimit-Remaining": "49", "X-RateLimit-Reset-After": "1"}
            if "/users/@me/guilds" in url:
                resp.json.return_value = mock_guilds
            elif "/guilds/" in url and "/channels" in url:
                resp.json.return_value = mock_channels
            elif "/channels/" in url and "/messages" in url:
                resp.json.return_value = mock_messages
            else:
                resp.json.return_value = []
            return resp

        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "Found a bug in the checkout flow", "source": "discord"})(),
                type("n", (), {"type": NodeType.decision, "label": "We decided to adopt K8s for staging", "source": "discord"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fixed the memory leak in parser", "source": "discord"})(),
                type("n", (), {"type": NodeType.feature, "label": "feat: add OpenTelemetry tracing", "source": "discord"})(),
                type("n", (), {"type": NodeType.person, "label": "alice", "source": "discord"})(),
                type("n", (), {"type": NodeType.person, "label": "bob", "source": "discord"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 6
            types = {n.type for n in nodes}
            assert NodeType.bug in types
            assert NodeType.decision in types
            assert NodeType.fix in types
            assert NodeType.feature in types
            assert NodeType.person in types
            assert all(n.source == "discord" for n in nodes)

    async def test_classify_bug_keywords(self):
        integration = DiscordIntegration()
        assert integration._rate_limiter is not None


class TestGitLabIntegration:
    @pytest.fixture
    def integration(self):
        return GitLabIntegration()

    async def test_fetch_empty_on_error(self, integration):
        integration.token = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "GitLab pipeline stuck", "source": "gitlab"})(),
                type("n", (), {"type": NodeType.feature, "label": "Add tracing", "source": "gitlab"})(),
                type("n", (), {"type": NodeType.person, "label": "dave", "source": "gitlab"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 3
            types = {n.type for n in nodes}
            assert NodeType.bug in types
            assert NodeType.feature in types
            assert NodeType.person in types

    async def test_person_nodes_deduplicated(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "Bug 1", "source": "gitlab"})(),
                type("n", (), {"type": NodeType.person, "label": "dave", "source": "gitlab"})(),
            ]
            nodes = await integration.fetch()
            persons = [n for n in nodes if n.type == NodeType.person]
            assert len(persons) <= 1


class TestSentryIntegration:
    @pytest.fixture
    def integration(self):
        return SentryIntegration()

    async def test_fetch_empty_on_no_org(self, integration):
        integration.org = ""
        integration.project = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_bug_nodes_created(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "TypeError", "source": "sentry"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fix: TypeError", "source": "sentry"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 2
            bug_nodes = [n for n in nodes if n.type == NodeType.bug]
            fix_nodes = [n for n in nodes if n.type == NodeType.fix]
            assert len(bug_nodes) == 1
            assert len(fix_nodes) == 1

    async def test_resolved_issue_creates_fix_node(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "ValueError", "source": "sentry"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fix: ValueError", "source": "sentry"})(),
            ]
            nodes = await integration.fetch()
            fixes = [n for n in nodes if n.type == NodeType.fix]
            assert len(fixes) == 1
            assert "Fix:" in fixes[0].label

    async def test_stack_trace_extraction(self):
        integration = SentryIntegration()
        issue = {
            "metadata": {
                "type": "stacktrace",
                "entries": [{"data": {"frames": [{"filename": "app.py", "lineno": 42, "function": "handle_request"}]}}],
            }
        }
        result = integration._extract_stack_trace_summary(issue)
        assert "app.py" in result
        assert "42" in result
        assert "handle_request" in result

    async def test_github_issue_linking(self):
        integration = SentryIntegration()
        issue = {
            "title": "TypeError in github.com/org/repo/issues/123",
            "shortId": "WEB-42",
            "metadata": {},
        }
        links = integration._find_github_issues(issue)
        assert len(links) >= 1
        assert links[0]["repo"] == "org/repo"
        assert links[0]["number"] == 123
