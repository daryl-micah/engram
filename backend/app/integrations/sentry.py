import logging

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class SentryIntegration(BaseIntegration):
    def __init__(self):
        self.token = settings.sentry_token
        self.org = settings.sentry_org
        self.project = settings.sentry_project

    async def fetch(self) -> list[EngramNode]:
        if not self.org or not self.project:
            logger.warning("Sentry: org and project required, skipping")
            return []

        try:
            async with httpx.AsyncClient() as client:
                url = f"https://sentry.io/api/0/projects/{self.org}/{self.project}/issues/"
                resp = await client.get(
                    url,
                    headers={"Authorization": f"Bearer {self.token}"},
                    params={"limit": 50, "statsPeriod": "90d"},
                )
                resp.raise_for_status()
                issues = resp.json()

                nodes = []
                for issue in issues:
                    label = issue.get("title", "Untitled")
                    culprit = issue.get("culprit", "")
                    level = issue.get("level", "error")
                    count = issue.get("count", 0)
                    first_seen = issue.get("firstSeen", "")
                    last_seen = issue.get("lastSeen", "")

                    nodes.append(EngramNode(
                        type=NodeType.bug,
                        label=label,
                        summary=f"{culprit} — {count} occurrences | last seen: {last_seen}",
                        source="sentry",
                        source_url=f"https://sentry.io/organizations/{self.org}/issues/{issue['id']}/",
                        content={
                            "issue_id": issue["id"],
                            "level": level,
                            "count": count,
                            "first_seen": first_seen,
                            "last_seen": last_seen,
                            "culprit": culprit,
                            "project": self.project,
                            "org": self.org,
                        },
                        tags=[level, self.project, "sentry"],
                    ))

            logger.info(f"Sentry: fetched {len(nodes)} issues from {self.org}/{self.project}")
            return nodes
        except Exception as e:
            logger.error(f"Sentry integration failed: {e}")
            return []
