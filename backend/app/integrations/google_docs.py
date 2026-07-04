import logging
from pathlib import Path

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/documents.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]

SEARCH_QUERY = (
    "mimeType='application/vnd.google-apps.document'"
    " and (name contains 'RFC'"
    " or name contains 'Design'"
    " or name contains 'ADR'"
    " or name contains 'Convention'"
    " or name contains 'Standard')"
)


class GoogleDocsIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.credentials_path = self._cred("credentials_path", settings.google_docs_credentials_path)
        self.token_path = self._cred("token_path", settings.google_docs_token_path) or "token.json"

    def _get_token(self) -> str | None:
        try:
            if self.credentials_path:
                cred_path = Path(self.credentials_path)
                if cred_path.exists():
                    from google.oauth2.service_account import Credentials as SACredentials
                    from google.auth.transport.requests import Request
                    creds = SACredentials.from_service_account_file(
                        str(cred_path), scopes=SCOPES
                    )
                    creds.refresh(Request())
                    return creds.token
            token_file = Path(self.token_path)
            if token_file.exists():
                from google.oauth2.credentials import Credentials
                creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
                if creds and creds.expired and creds.refresh_token:
                    from google.auth.transport.requests import Request
                    creds.refresh(Request())
                    token_file.write_text(creds.to_json())
                if creds and creds.valid:
                    return creds.token
        except Exception as e:
            logger.warning(f"Could not obtain Google token: {e}")
        return None

    def _classify(self, name: str) -> NodeType:
        lower = name.lower()
        if "adr" in lower or "rfc" in lower:
            return NodeType.decision
        if "convention" in lower or "standard" in lower or "guide" in lower:
            return NodeType.convention
        return NodeType.feature

    def _extract_summary(self, doc_data: dict, fallback: str) -> str:
        content = (doc_data.get("body") or {}).get("content", [])
        parts = []
        for elem in content[:10]:
            para = elem.get("paragraph")
            if not para:
                continue
            text = "".join(
                e.get("textRun", {}).get("content", "")
                for e in para.get("elements", [])
            ).strip()
            if text:
                parts.append(text)
        if parts:
            return " | ".join(parts[:2])
        return f"Google Doc: {fallback}"

    async def fetch(self) -> list[EngramNode]:
        token = self._get_token()
        if not token:
            logger.warning("Google Docs: no valid token available")
            return []
        try:
            async with httpx.AsyncClient(
                base_url="https://www.googleapis.com",
                headers={"Authorization": f"Bearer {token}"},
            ) as client:
                drive_resp = await client.get(
                    "/drive/v3/files",
                    params={
                        "q": SEARCH_QUERY,
                        "fields": "files(id,name,webViewLink,modifiedTime,lastModifyingUser)",
                        "pageSize": 50,
                        "orderBy": "modifiedTime desc",
                    },
                )
                drive_resp.raise_for_status()
                files = drive_resp.json().get("files", [])

                nodes = []
                seen_users = {}

                for f in files:
                    doc_name = f.get("name", "Untitled")
                    doc_id = f.get("id", "")

                    doc_resp = await client.get(f"/docs/v1/documents/{doc_id}")
                    doc_resp.raise_for_status()
                    doc_data = doc_resp.json()

                    node_type = self._classify(doc_name)
                    summary = self._extract_summary(doc_data, doc_name)

                    nodes.append(EngramNode(
                        type=node_type,
                        label=f"Google Docs: {doc_name}",
                        summary=summary,
                        source="google_docs",
                        source_url=f.get("webViewLink", ""),
                        content={
                            "doc_id": doc_id,
                            "modified_time": f.get("modifiedTime", ""),
                        },
                        tags=[doc_name[:20].lower().replace(" ", "_")],
                    ))

                    modifier = f.get("lastModifyingUser", {}) or {}
                    email = modifier.get("emailAddress") if isinstance(modifier, dict) else None
                    if email and email not in seen_users:
                        seen_users[email] = True
                        nodes.append(EngramNode(
                            type=NodeType.person,
                            label=modifier.get("displayName", email) if isinstance(modifier, dict) else email,
                            summary=f"Google Docs author on {doc_name}",
                            source="google_docs",
                            content={"email": email},
                            tags=["google-docs"],
                        ))

                logger.info(f"Google Docs: fetched {len(nodes)} nodes from {len(files)} docs")
                return nodes
        except Exception as e:
            logger.error(f"Google Docs integration failed: {e}")
            return []
