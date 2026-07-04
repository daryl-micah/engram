from abc import ABC, abstractmethod

from app.models.nodes import EngramNode


class BaseIntegration(ABC):
    """Base class for all source integrations.

    Credentials may be injected per connection (``creds`` — from the per-user
    vault) and otherwise fall back to the global ``settings`` (env). Subclasses
    read individual values via :meth:`_cred`.
    """

    def __init__(self, creds: dict[str, str] | None = None):
        self.creds = creds or {}

    def _cred(self, key: str, fallback: str = "") -> str:
        value = self.creds.get(key)
        return value if value not in (None, "") else fallback

    @abstractmethod
    async def fetch(self) -> list[EngramNode]:
        ...
