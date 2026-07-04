from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://engram:engram@localhost:5432/engram"
    github_token: str = ""
    slack_token: str = ""
    notion_token: str = ""
    discord_token: str = ""
    gitlab_token: str = ""
    gitlab_url: str = "https://gitlab.com"
    sentry_token: str = ""
    sentry_org: str = ""
    sentry_project: str = ""
    linear_api_key: str = ""
    jira_url: str = ""
    jira_email: str = ""
    jira_token: str = ""
    confluence_token: str = ""
    confluence_url: str = ""
    confluence_space_keys: str = ""
    datadog_api_key: str = ""
    datadog_app_key: str = ""
    datadog_monitor_tags: str = ""
    google_docs_credentials_path: str = ""
    google_docs_token_path: str = ""
    mock_mode: bool = True
    disabled_integrations: str = ""  # Comma-separated list of disabled integrations

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
