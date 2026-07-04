"""Per-user integration credential store.

Secrets (API tokens, URLs) that a user enters through the UI are encrypted with
Fernet and kept keyed by ``(user_id, integration_name)``. The public interface
is async and storage-agnostic so a database backend can be dropped in later
without touching callers — today it keeps an in-process dict (per-user
isolation holds for the running server; persistence across restarts is a
follow-up).

Nothing here is ever logged in the clear.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
from dataclasses import dataclass, field

from cryptography.fernet import Fernet, InvalidToken

from app.config import settings

logger = logging.getLogger("engram.vault")


def _derive_fernet() -> Fernet:
    key = settings.credential_encryption_key.strip()
    if key:
        return Fernet(key.encode())
    # Deterministic dev-only key so restarts can still decrypt within a session.
    logger.warning(
        "CREDENTIAL_ENCRYPTION_KEY not set — using an insecure derived dev key. "
        "Set a real key in production."
    )
    seed = hashlib.sha256(b"engram-dev-credential-key").digest()
    return Fernet(base64.urlsafe_b64encode(seed))


@dataclass
class Connection:
    name: str
    enabled: bool = True
    secrets: dict[str, str] = field(default_factory=dict)


class CredentialVault:
    def __init__(self) -> None:
        self._fernet = _derive_fernet()
        # user_id -> name -> encrypted secrets blob (bytes)
        self._store: dict[str, dict[str, bytes]] = {}
        # user_id -> name -> enabled flag
        self._enabled: dict[str, dict[str, bool]] = {}

    # -- internal helpers ------------------------------------------------
    def _encrypt(self, secrets: dict[str, str]) -> bytes:
        return self._fernet.encrypt(json.dumps(secrets).encode())

    def _decrypt(self, blob: bytes) -> dict[str, str]:
        try:
            return json.loads(self._fernet.decrypt(blob).decode())
        except (InvalidToken, ValueError):
            logger.error("Failed to decrypt stored credentials")
            return {}

    # -- public API ------------------------------------------------------
    async def upsert(self, user_id: str, name: str, secrets: dict[str, str]) -> None:
        # Merge into existing secrets so a partial update doesn't wipe fields.
        existing = await self.get_secrets(user_id, name)
        existing.update({k: v for k, v in secrets.items() if v != ""})
        self._store.setdefault(user_id, {})[name] = self._encrypt(existing)
        self._enabled.setdefault(user_id, {}).setdefault(name, True)

    async def get_secrets(self, user_id: str, name: str) -> dict[str, str]:
        blob = self._store.get(user_id, {}).get(name)
        return self._decrypt(blob) if blob else {}

    async def has(self, user_id: str, name: str) -> bool:
        return bool(self._store.get(user_id, {}).get(name))

    async def is_enabled(self, user_id: str, name: str) -> bool:
        return self._enabled.get(user_id, {}).get(name, True)

    async def set_enabled(self, user_id: str, name: str, enabled: bool) -> None:
        self._enabled.setdefault(user_id, {})[name] = enabled

    async def delete(self, user_id: str, name: str) -> None:
        self._store.get(user_id, {}).pop(name, None)
        self._enabled.get(user_id, {}).pop(name, None)

    async def list_names(self, user_id: str) -> set[str]:
        return set(self._store.get(user_id, {}).keys())


# Process-wide singleton.
vault = CredentialVault()
