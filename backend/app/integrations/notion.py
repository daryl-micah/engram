import logging

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class NotionIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.notion_token)

    async def fetch(self) -> list[EngramNode]:
        try:
            from notion_client import Client
            notion = Client(auth=self.token)
            nodes = []

            db_results = notion.search(filter={"property": "object", "value": "database"}).get("results", [])

            for db in db_results[:5]:
                pages = notion.databases.query(database_id=db["id"], page_size=20)
                for page in pages["results"]:
                    props = page.get("properties", {})
                    title = self._extract_title(props)

                    node_type = NodeType.convention if any(kw in (title or "").lower() for kw in ["convention", "guide", "standard", "style"]) else NodeType.decision

                    nodes.append(EngramNode(
                        type=node_type,
                        label=title or "Untitled",
                        summary=f"Notion page in database '{(db.get('title') or [{}])[0].get('text', {}).get('content', 'unknown')}'",
                        source="notion",
                        source_url=page.get("url", ""),
                        content={"database": db.get("id", ""), "page_id": page["id"]},
                        tags=[db.get("id", "")],
                    ))

            logger.info(f"Notion: fetched {len(nodes)} pages")
            return nodes
        except Exception as e:
            logger.error(f"Notion integration failed: {e}")
            return []

    def _extract_title(self, props: dict) -> str | None:
        for prop in props.values():
            if prop.get("type") == "title":
                return " ".join(t.get("text", {}).get("content", "") for t in prop.get("title", []))
        return None
