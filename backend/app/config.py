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
    mock_mode: bool = True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
