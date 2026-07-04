import logging
import base64

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

JQL = "updated >= -30d ORDER BY updated DESC"
FIELDS = ["summary", "description", "issuetype", "status", "labels", "assignee", "reporter", "created", "updated", "project"]


class JiraIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.url = self._cred("url", settings.jira_url).rstrip("/")
        self.email = self._cred("email", settings.jira_email)
        self.token = self._cred("token", settings.jira_token)

    def _auth_header(self):
        raw = f"{self.email}:{self.token}"
        return {"Authorization": f"Basic {base64.b64encode(raw.encode()).decode()}"}

    async def fetch(self) -> list[EngramNode]:
        if not self.url or not self.email or not self.token:
            logger.warning("Jira: url, email, and token required, skipping")
            return []

        try:
            async with httpx.AsyncClient() as client:
                search_url = f"{self.url}/rest/api/3/search"
                params = {
                    "jql": JQL,
                    "maxResults": 50,
                    "fields": ",".join(FIELDS),
                }
                resp = await client.get(
                    search_url,
                    headers=self._auth_header(),
                    params=params,
                )
                resp.raise_for_status()
                data = resp.json()
                issues = data.get("issues", [])

                nodes = []
                seen_users: dict[str, str] = {}

                for issue in issues:
                    fields = issue.get("fields", {})
                    issuetype = (fields.get("issuetype") or {}).get("name", "")
                    status_name = (fields.get("status") or {}).get("name", "")
                    labels = fields.get("labels", [])
                    summary = fields.get("summary", "Untitled") or "Untitled"
                    description = (fields.get("description") or "")[:300]
                    project_key = (fields.get("project") or {}).get("key", "")

                    node_type = self._map_issue_type(issuetype, status_name, labels)

                    nodes.append(EngramNode(
                        type=node_type,
                        label=summary,
                        summary=description or f"{issuetype} in {project_key} — {status_name}",
                        source="jira",
                        source_url=f"{self.url}/browse/{issue['key']}",
                        content={
                            "project": project_key,
                            "issue_key": issue["key"],
                            "issue_type": issuetype,
                            "status": status_name,
                        },
                        tags=[project_key] + labels + [issuetype.lower()],
                    ))

                    assignee = fields.get("assignee")
                    if assignee and assignee.get("displayName") and assignee["accountId"] not in seen_users:
                        seen_users[assignee["accountId"]] = assignee["displayName"]
                        nodes.append(EngramNode(
                            type=NodeType.person,
                            label=assignee["displayName"],
                            summary=f"Jira assignee on {project_key}",
                            source="jira",
                            source_url=f"{self.url}/jira/people/{assignee['accountId']}",
                            content={"account_id": assignee["accountId"], "project": project_key},
                            tags=[project_key, "jira-user"],
                        ))

                    reporter = fields.get("reporter")
                    if reporter and reporter.get("displayName") and reporter["accountId"] not in seen_users:
                        seen_users[reporter["accountId"]] = reporter["displayName"]
                        nodes.append(EngramNode(
                            type=NodeType.person,
                            label=reporter["displayName"],
                            summary=f"Jira reporter on {project_key}",
                            source="jira",
                            source_url=f"{self.url}/jira/people/{reporter['accountId']}",
                            content={"account_id": reporter["accountId"], "project": project_key},
                            tags=[project_key, "jira-user"],
                        ))

            logger.info(f"Jira: fetched {len(nodes)} issues")
            return nodes
        except Exception as e:
            logger.error(f"Jira integration failed: {e}")
            return []

    def _map_issue_type(self, issuetype: str, status: str, labels: list[str]) -> NodeType:
        if any(kw in issuetype.lower() for kw in ["bug", "defect"]):
            if status.lower() in ("done", "closed", "resolved"):
                return NodeType.fix
            return NodeType.bug
        if any(kw in issuetype.lower() for kw in ["epic"]):
            return NodeType.decision
        if any(kw in issuetype.lower() for kw in ["story", "task", "feature", "improvement"]):
            return NodeType.feature
        if any(kw in issuetype.lower() for kw in ["convention", "standard"]):
            return NodeType.convention
        return NodeType.feature
