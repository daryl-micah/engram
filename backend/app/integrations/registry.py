"""Single source of truth for integrations: display metadata, the concrete
class, the credential fields the UI should collect, and which env setting acts
as the legacy fallback.

Both the API routes and the harvest agent import from here so the set of
sources — and how to connect them — is defined exactly once.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app.config import settings
from app.integrations.base import BaseIntegration
from app.integrations.github import GitHubIntegration
from app.integrations.slack import SlackIntegration
from app.integrations.notion import NotionIntegration
from app.integrations.discord import DiscordIntegration
from app.integrations.gitlab import GitLabIntegration
from app.integrations.sentry import SentryIntegration
from app.integrations.linear import LinearIntegration
from app.integrations.jira import JiraIntegration
from app.integrations.confluence import ConfluenceIntegration
from app.integrations.datadog import DatadogIntegration
from app.integrations.google_docs import GoogleDocsIntegration


@dataclass
class CredField:
    key: str
    label: str
    type: str = "password"  # "password" | "text"
    required: bool = True
    placeholder: str = ""
    help: str = ""


@dataclass
class IntegrationSpec:
    name: str
    display_name: str
    cls: type[BaseIntegration]
    fields: list[CredField]
    # settings attribute whose non-empty value means "configured via env"
    env_field: str
    docs_url: str = ""


REGISTRY: dict[str, IntegrationSpec] = {
    "github": IntegrationSpec(
        "github", "GitHub", GitHubIntegration,
        [CredField("token", "Personal Access Token", help="Needs 'repo' scope.")],
        "github_token", "https://github.com/settings/tokens",
    ),
    "slack": IntegrationSpec(
        "slack", "Slack", SlackIntegration,
        [CredField("token", "Bot / User OAuth Token", placeholder="xoxb-…")],
        "slack_token", "https://api.slack.com/apps",
    ),
    "notion": IntegrationSpec(
        "notion", "Notion", NotionIntegration,
        [CredField("token", "Internal Integration Secret", placeholder="secret_…")],
        "notion_token", "https://www.notion.so/my-integrations",
    ),
    "discord": IntegrationSpec(
        "discord", "Discord", DiscordIntegration,
        [CredField("token", "Bot Token")],
        "discord_token", "https://discord.com/developers/applications",
    ),
    "gitlab": IntegrationSpec(
        "gitlab", "GitLab", GitLabIntegration,
        [
            CredField("token", "Personal Access Token", help="Needs 'read_api' scope."),
            CredField("url", "GitLab URL", type="text", required=False,
                      placeholder="https://gitlab.com"),
        ],
        "gitlab_token", "https://gitlab.com/-/profile/personal_access_tokens",
    ),
    "sentry": IntegrationSpec(
        "sentry", "Sentry", SentryIntegration,
        [
            CredField("token", "Auth Token"),
            CredField("org", "Organization Slug", type="text"),
            CredField("project", "Project Slug", type="text", required=False),
        ],
        "sentry_token", "https://sentry.io/settings/account/api/auth-tokens/",
    ),
    "linear": IntegrationSpec(
        "linear", "Linear", LinearIntegration,
        [CredField("api_key", "API Key", placeholder="lin_api_…")],
        "linear_api_key", "https://linear.app/settings/api",
    ),
    "jira": IntegrationSpec(
        "jira", "Jira", JiraIntegration,
        [
            CredField("url", "Jira URL", type="text",
                      placeholder="https://your-org.atlassian.net"),
            CredField("email", "Account Email", type="text"),
            CredField("token", "API Token"),
        ],
        "jira_token", "https://id.atlassian.com/manage-profile/security/api-tokens",
    ),
    "confluence": IntegrationSpec(
        "confluence", "Confluence", ConfluenceIntegration,
        [
            CredField("token", "API Token"),
            CredField("url", "Confluence URL", type="text",
                      placeholder="https://your-org.atlassian.net/wiki"),
            CredField("space_keys", "Space Keys", type="text", required=False,
                      help="Comma-separated, e.g. ENG,OPS"),
        ],
        "confluence_token", "https://id.atlassian.com/manage-profile/security/api-tokens",
    ),
    "datadog": IntegrationSpec(
        "datadog", "Datadog", DatadogIntegration,
        [
            CredField("api_key", "API Key"),
            CredField("app_key", "Application Key"),
            CredField("monitor_tags", "Monitor Tags", type="text", required=False),
        ],
        "datadog_api_key", "https://app.datadoghq.com/organization-settings/api-keys",
    ),
    "google_docs": IntegrationSpec(
        "google_docs", "Google Docs", GoogleDocsIntegration,
        [
            CredField("credentials_path", "Service Account JSON Path", type="text"),
            CredField("token_path", "Token Path", type="text", required=False),
        ],
        "google_docs_credentials_path", "https://console.cloud.google.com/apis/credentials",
    ),
}


def env_configured(name: str) -> bool:
    spec = REGISTRY.get(name)
    return bool(spec and getattr(settings, spec.env_field, ""))
