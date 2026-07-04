import logging
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

CQL_TEMPLATE = (
    "type=page"
    " and (title~'ADR' or title~'RFC' or title~'Design' or title~'Convention' or label='decision')"
)


class ConfluenceIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.confluence_token)
        base = self._cred("url", settings.confluence_url).rstrip("/")
        self.api_base = urljoin(base + "/", "rest/api")
        self.content_url = urljoin(self.api_base + "/", "content")
        self.space_keys = [s.strip() for s in self._cred("space_keys", settings.confluence_space_keys).split(",") if s.strip()]

    def _auth_headers(self) -> dict:
        return {"Authorization": f"Bearer {self.token}"}

    def _classify(self, title: str) -> NodeType:
        lower = title.lower()
        if "adr" in lower or "rfc" in lower:
            return NodeType.decision
        if "convention" in lower or "guide" in lower or "standard" in lower:
            return NodeType.convention
        if "design" in lower:
            return NodeType.feature
        if "decision" in lower:
            return NodeType.decision
        return NodeType.feature

    def _extract_summary(self, body_html: str, fallback: str) -> str:
        if not body_html:
            return f"Confluence: {fallback}"
        soup = BeautifulSoup(body_html, "html.parser")
        parts = []
        for tag in soup.find_all(["h1", "h2", "h3", "p"]):
            text = tag.get_text(strip=True)
            if text:
                parts.append(text)
            if len(parts) >= 3:
                break
        return " | ".join(parts)

    def _build_cql(self) -> str:
        cql = CQL_TEMPLATE
        if self.space_keys:
            space_clause = " or ".join(f"space='{s}'" for s in self.space_keys)
            cql = f"({space_clause}) and {cql}"
        return cql

    async def fetch(self) -> list[EngramNode]:
        if not self.token or not settings.confluence_url:
            logger.warning("Confluence: token and url required, skipping")
            return []
        try:
            async with httpx.AsyncClient(headers=self._auth_headers()) as client:
                # Search for pages
                search_resp = await client.get(
                    self.content_url,
                    params={
                        "cql": self._build_cql(),
                        "expand": "body.storage,version",
                        "limit": 50,
                    },
                )
                search_resp.raise_for_status()
                pages = search_resp.json().get("results", [])

                nodes = []
                seen_users = {}

                for page in pages:
                    title = page.get("title", "Untitled")
                    page_id = page["id"]
                    version = page.get("version", {})
                    author = version.get("by", {}) if version else {}

                    body_storage = (page.get("body") or {}).get("storage", {})
                    body_html = body_storage.get("value", "")

                    node_type = self._classify(title)
                    summary = self._extract_summary(body_html, title)

                    source_url = self._page_url(page_id)

                    nodes.append(EngramNode(
                        type=node_type,
                        label=f"Confluence: {title}",
                        summary=summary,
                        source="confluence",
                        source_url=source_url,
                        content={
                            "page_id": page_id,
                            "space": (page.get("space") or {}).get("key", ""),
                            "version": version.get("number"),
                            "author": author.get("displayName", ""),
                        },
                        tags=[(page.get("space") or {}).get("key", "").lower(), "confluence"],
                    ))

                    # Person node for author
                    author_email = author.get("email", "") if isinstance(author, dict) else ""
                    author_name = author.get("displayName", "") if isinstance(author, dict) else ""
                    if author_email and author_email not in seen_users:
                        seen_users[author_email] = True
                        nodes.append(EngramNode(
                            type=NodeType.person,
                            label=author_name or author_email,
                            summary=f"Confluence author on {title}",
                            source="confluence",
                            content={"email": author_email, "display_name": author_name},
                            tags=["confluence-user"],
                        ))

                logger.info(f"Confluence: fetched {len(nodes)} nodes from {len(pages)} pages")
                return nodes
        except Exception as e:
            logger.error(f"Confluence integration failed: {e}")
            return []

    def _page_url(self, page_id: str) -> str:
        base = settings.confluence_url.rstrip("/")
        return f"{base}/spaces/{page_id}" if "/wiki" in base else f"{base}/pages/{page_id}"
