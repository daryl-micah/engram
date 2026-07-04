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

    # --- Auth (Clerk) ---
    # When True (default), state-changing endpoints require a valid Clerk
    # session token. Set AUTH_ENABLED=false only for local dev / tests.
    auth_enabled: bool = True
    # Clerk Frontend API URL, e.g. "https://your-app.clerk.accounts.dev" or a
    # custom domain like "https://clerk.yourdomain.com". Used as the JWT issuer
    # and to derive the JWKS endpoint.
    clerk_issuer: str = ""
    # Optional comma-separated list of allowed `azp` (authorized party) values,
    # typically your frontend origins. Empty disables the azp check.
    clerk_authorized_parties: str = "http://localhost:3000"

    # Fernet key (urlsafe base64, 32 bytes) used to encrypt stored integration
    # credentials at rest. Generate with:
    #   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    # If empty, a deterministic dev key is derived (NOT for production).
    credential_encryption_key: str = ""

    # --- CORS ---
    # Comma-separated list of exact browser origins allowed to call the API
    # directly. Never use "*" here — the frontend reaches the backend via its
    # own server-side proxy, so this is only a safety net.
    frontend_origins: str = "http://localhost:3000"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.frontend_origins.split(",") if o.strip()]

    @property
    def authorized_parties(self) -> list[str]:
        return [p.strip() for p in self.clerk_authorized_parties.split(",") if p.strip()]


settings = Settings()
