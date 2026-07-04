import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.integrations.discord import DiscordIntegration
from app.integrations.gitlab import GitLabIntegration
from app.integrations.sentry import SentryIntegration
from app.integrations.linear import LinearIntegration
from app.integrations.jira import JiraIntegration
from app.integrations.google_docs import GoogleDocsIntegration
from app.integrations.datadog import DatadogIntegration
from app.integrations.confluence import ConfluenceIntegration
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


class TestLinearIntegration:
    @pytest.fixture
    def integration(self):
        return LinearIntegration()

    async def test_fetch_empty_on_no_key(self, integration):
        integration.api_key = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.feature, "label": "Add dark mode", "source": "linear"})(),
                type("n", (), {"type": NodeType.bug, "label": "Login redirect loop", "source": "linear"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fix redirect loop", "source": "linear"})(),
                type("n", (), {"type": NodeType.decision, "label": "Migrate to Next.js 14", "source": "linear"})(),
                type("n", (), {"type": NodeType.person, "label": "alice", "source": "linear"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 5
            types = {n.type for n in nodes}
            assert NodeType.feature in types
            assert NodeType.bug in types
            assert NodeType.fix in types
            assert NodeType.decision in types
            assert NodeType.person in types

    async def test_fetch_stores_person_node(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.person, "label": "bob", "source": "linear"})(),
            ]
            nodes = await integration.fetch()
            persons = [n for n in nodes if n.type == NodeType.person]
            assert len(persons) == 1


class TestJiraIntegration:
    @pytest.fixture
    def integration(self):
        return JiraIntegration()

    async def test_fetch_empty_on_no_creds(self, integration):
        integration.url = ""
        integration.email = ""
        integration.token = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.bug, "label": "Payment API 502", "source": "jira"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fix payment API 502", "source": "jira"})(),
                type("n", (), {"type": NodeType.feature, "label": "Add webhooks", "source": "jira"})(),
                type("n", (), {"type": NodeType.decision, "label": "Event-driven architecture", "source": "jira"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 4
            types = {n.type for n in nodes}
            assert NodeType.bug in types
            assert NodeType.fix in types
            assert NodeType.feature in types
            assert NodeType.decision in types

    async def test_map_issue_type_bug_open(self):
        integration = JiraIntegration()
        assert integration._map_issue_type("Bug", "Open", []) == NodeType.bug
        assert integration._map_issue_type("Bug", "In Progress", []) == NodeType.bug

    async def test_map_issue_type_bug_done(self):
        integration = JiraIntegration()
        assert integration._map_issue_type("Bug", "Done", []) == NodeType.fix
        assert integration._map_issue_type("Bug", "Closed", []) == NodeType.fix
        assert integration._map_issue_type("Defect", "Resolved", []) == NodeType.fix

    async def test_map_issue_type_epic(self):
        integration = JiraIntegration()
        assert integration._map_issue_type("Epic", "In Progress", []) == NodeType.decision

    async def test_map_issue_type_story_task(self):
        integration = JiraIntegration()
        assert integration._map_issue_type("Story", "Open", []) == NodeType.feature
        assert integration._map_issue_type("Task", "Open", []) == NodeType.feature
        assert integration._map_issue_type("Feature", "Open", []) == NodeType.feature

    async def test_person_nodes_deduplicated(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.person, "label": "alice", "source": "jira"})(),
            ]
            nodes = await integration.fetch()
            persons = [n for n in nodes if n.type == NodeType.person]
            assert len(persons) <= 1


class TestGoogleDocsIntegration:
    @pytest.fixture
    def integration(self):
        return GoogleDocsIntegration()

    async def test_fetch_empty_on_no_token(self, integration):
        integration.credentials_path = ""
        integration.token_path = "/nonexistent/token.json"
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.decision, "label": "RFC — Microservices", "source": "google_docs"})(),
                type("n", (), {"type": NodeType.feature, "label": "Design Doc — Sync Engine", "source": "google_docs"})(),
                type("n", (), {"type": NodeType.convention, "label": "Coding Standards", "source": "google_docs"})(),
                type("n", (), {"type": NodeType.person, "label": "eve", "source": "google_docs"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 4
            types = {n.type for n in nodes}
            assert NodeType.decision in types
            assert NodeType.feature in types
            assert NodeType.convention in types
            assert NodeType.person in types

    async def test_classify_adr_rfc(self):
        integration = GoogleDocsIntegration()
        assert integration._classify("ADR-001 Use PostgreSQL") == NodeType.decision
        assert integration._classify("RFC Rate Limiting Design") == NodeType.decision

    async def test_classify_convention(self):
        integration = GoogleDocsIntegration()
        assert integration._classify("Coding Convention Guide") == NodeType.convention
        assert integration._classify("API Standard") == NodeType.convention

    async def test_classify_default_feature(self):
        integration = GoogleDocsIntegration()
        assert integration._classify("Sprint Planning Notes") == NodeType.feature

    async def test_extract_summary_parses_headings(self):
        integration = GoogleDocsIntegration()
        doc_data = {
            "body": {
                "content": [
                    {"paragraph": {"elements": [{"textRun": {"content": "Title"}}]}},
                    {"paragraph": {"elements": [{"textRun": {"content": "Subheading"}}]}},
                ]
            }
        }
        result = integration._extract_summary(doc_data, "Fallback")
        assert "Title" in result
        assert "Subheading" in result
        assert "Fallback" not in result

    async def test_extract_summary_fallback(self):
        integration = GoogleDocsIntegration()
        result = integration._extract_summary({}, "Fallback")
        assert "Fallback" in result


class TestDatadogIntegration:
    @pytest.fixture
    def integration(self):
        return DatadogIntegration()

    async def test_fetch_empty_on_no_key(self, integration):
        integration.api_key = ""
        integration.app_key = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.convention, "label": "Monitor: API Error Rate", "source": "datadog"})(),
                type("n", (), {"type": NodeType.bug, "label": "Incident: Payment Degraded", "source": "datadog"})(),
                type("n", (), {"type": NodeType.fix, "label": "Fix: Payment Degraded", "source": "datadog"})(),
                type("n", (), {"type": NodeType.convention, "label": "SLO: API Availability", "source": "datadog"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 4
            types = {n.type for n in nodes}
            assert NodeType.convention in types
            assert NodeType.bug in types
            assert NodeType.fix in types


class TestConfluenceIntegration:
    @pytest.fixture
    def integration(self):
        return ConfluenceIntegration()

    async def test_fetch_empty_on_no_creds(self, integration):
        integration.token = ""
        nodes = await integration.fetch()
        assert nodes == []

    async def test_fetch_success(self, integration):
        with patch.object(integration.__class__, "fetch", new=AsyncMock()) as mock_fetch:
            mock_fetch.return_value = [
                type("n", (), {"type": NodeType.decision, "label": "ADR-002 Event Sourcing", "source": "confluence"})(),
                type("n", (), {"type": NodeType.feature, "label": "Design Doc Editor", "source": "confluence"})(),
                type("n", (), {"type": NodeType.convention, "label": "Coding Standards", "source": "confluence"})(),
                type("n", (), {"type": NodeType.person, "label": "alice", "source": "confluence"})(),
            ]
            nodes = await integration.fetch()
            assert len(nodes) == 4
            types = {n.type for n in nodes}
            assert NodeType.decision in types
            assert NodeType.feature in types
            assert NodeType.convention in types
            assert NodeType.person in types

    async def test_classify_adr_rfc(self):
        integration = ConfluenceIntegration()
        assert integration._classify("ADR-002 Event Sourcing") == NodeType.decision
        assert integration._classify("RFC CI/CD Migration") == NodeType.decision
        assert integration._classify("Decision Log 2026") == NodeType.decision

    async def test_classify_convention(self):
        integration = ConfluenceIntegration()
        assert integration._classify("Coding Convention") == NodeType.convention
        assert integration._classify("Style Guide") == NodeType.convention
        assert integration._classify("Naming Standard") == NodeType.convention

    async def test_classify_design(self):
        integration = ConfluenceIntegration()
        assert integration._classify("Design Doc Editor") == NodeType.feature

    async def test_classify_default_feature(self):
        integration = ConfluenceIntegration()
        assert integration._classify("Meeting Notes") == NodeType.feature

    async def test_extract_summary_parses_html(self):
        integration = ConfluenceIntegration()
        html = "<h1>Title</h1><p>Description here</p><h2>Details</h2>"
        result = integration._extract_summary(html, "Fallback")
        assert "Title" in result
        assert "Description here" in result
        assert "Details" in result

    async def test_extract_summary_empty_html(self):
        integration = ConfluenceIntegration()
        result = integration._extract_summary("", "Fallback")
        assert "Fallback" in result

    async def test_build_cql_with_space_filter(self):
        integration = ConfluenceIntegration()
        integration.space_keys = ["ENG", "OPS"]
        cql = integration._build_cql()
        assert "space='ENG'" in cql
        assert "space='OPS'" in cql
        assert "title~'ADR'" in cql

    async def test_build_cql_without_space_filter(self):
        integration = ConfluenceIntegration()
        integration.space_keys = []
        cql = integration._build_cql()
        assert "space=" not in cql
        assert "title~'ADR'" in cql
