"""Clerk session-token authentication for state-changing endpoints.

The frontend never talks to this API directly from the browser; its Next.js
server-side proxy attaches the caller's short-lived Clerk session JWT as a
`Bearer` token. We verify that JWT here against Clerk's published JWKS.

Security posture: **fail closed**. If auth is enabled but misconfigured (no
issuer), every protected request is rejected rather than silently allowed.
Set ``AUTH_ENABLED=false`` (local dev / tests) to bypass entirely.
"""

from __future__ import annotations

import logging

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

logger = logging.getLogger("engram.auth")

# Do not auto-error: we want a 401 (not 403) and a consistent error body.
_bearer = HTTPBearer(auto_error=False)

_jwks_client: PyJWKClient | None = None


def _get_jwks_client() -> PyJWKClient:
    """Lazily build (and cache) a JWKS client for the configured issuer."""
    global _jwks_client
    if _jwks_client is None:
        issuer = settings.clerk_issuer.rstrip("/")
        if not issuer:
            # Fail closed: enabled auth with no issuer is a misconfiguration.
            logger.error("AUTH_ENABLED but CLERK_ISSUER is not set")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication is not configured on the server.",
            )
        _jwks_client = PyJWKClient(f"{issuer}/.well-known/jwks.json")
    return _jwks_client


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def _verify_token(token: str) -> dict:
    """Verify a Clerk session JWT and return its claims, or raise 401."""
    issuer = settings.clerk_issuer.rstrip("/")
    try:
        signing_key = _get_jwks_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=issuer,
            # Clerk session tokens carry no `aud`; identity is bound via `azp`.
            options={"verify_aud": False},
            leeway=10,  # tolerate minor clock skew on short-lived tokens
        )
    except HTTPException:
        raise
    except jwt.PyJWTError as exc:
        logger.warning("JWT verification failed: %s", exc)
        raise _unauthorized("Invalid or expired token.")
    except Exception as exc:  # JWKS fetch / network / unexpected
        logger.error("Auth verification error: %s", exc)
        raise _unauthorized("Could not verify token.")

    # Optional authorized-party check (defense in depth against token replay
    # from other Clerk-authenticated apps).
    allowed = settings.authorized_parties
    if allowed:
        azp = claims.get("azp")
        if azp and azp not in allowed:
            logger.warning("Rejected token with azp=%s", azp)
            raise _unauthorized("Token not authorized for this application.")

    return claims


async def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict | None:
    """Dependency for state-changing routes: a valid token is mandatory.

    Returns decoded claims (or ``None`` when auth is disabled). Raises 401 if
    the token is missing or invalid.
    """
    if not settings.auth_enabled:
        return None
    if credentials is None or not credentials.credentials:
        raise _unauthorized("Missing bearer token.")
    return _verify_token(credentials.credentials)


async def optional_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict | None:
    """Dependency for per-user reads: identify the caller if a token is present.

    Returns claims when a valid token is supplied, ``None`` when none is (the
    request is served from the shared/public partition). A *present but invalid*
    token is still rejected with 401.
    """
    if not settings.auth_enabled:
        return None
    if credentials is None or not credentials.credentials:
        return None
    return _verify_token(credentials.credentials)
