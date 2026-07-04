import logging

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

TEAMS_QUERY = """
query {
  teams {
    nodes { id name key }
  }
}
"""

ISSUES_QUERY = """
query ($teamId: String!, $cursor: String) {
  issues(
    first: 50
    filter: { team: { id: { eq: $teamId } } }
    orderBy: updatedAt
    after: $cursor
  ) {
    nodes {
      id
      title
      description
      url
      createdAt
      completedAt
      state { name type }
      labels { nodes { name } }
      assignee { id name displayName }
    }
    pageInfo { hasNextPage endCursor }
  }
}
"""


class LinearIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.api_key = self._cred("api_key", settings.linear_api_key)
        self.api_url = "https://api.linear.app/graphql"

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def fetch(self) -> list[EngramNode]:
        try:
            nodes = []
            seen_users: dict[str, str] = {}

            async with httpx.AsyncClient() as client:
                teams_resp = await client.post(
                    self.api_url,
                    headers=self._headers(),
                    json={"query": TEAMS_QUERY},
                )
                teams_resp.raise_for_status()
                teams_data = teams_resp.json()
                teams = (teams_data.get("data", {}) or {}).get("teams", {}).get("nodes", [])

                for team in teams:
                    cursor = None
                    has_more = True

                    while has_more:
                        resp = await client.post(
                            self.api_url,
                            headers=self._headers(),
                            json={"query": ISSUES_QUERY, "variables": {"teamId": team["id"], "cursor": cursor}},
                        )
                        resp.raise_for_status()
                        data = resp.json().get("data", {})
                        issues_data = data.get("issues", {}) if data else {}
                        issues = issues_data.get("nodes", [])

                        for issue in issues:
                            labels = [lb["name"] for lb in (issue.get("labels") or {}).get("nodes", [])]
                            state_type = (issue.get("state") or {}).get("type", "")
                            completed = issue.get("completedAt")

                            node_type = NodeType.feature
                            if "bug" in [lb.lower() for lb in labels]:
                                node_type = NodeType.bug
                            if state_type == "completed" and node_type == NodeType.bug:
                                node_type = NodeType.fix

                            node_type = NodeType.decision if state_type == "canceled" else node_type

                            nodes.append(EngramNode(
                                type=node_type,
                                label=issue["title"],
                                summary=(issue.get("description") or "No description")[:300],
                                source="linear",
                                source_url=issue.get("url", ""),
                                content={
                                    "team": team["name"],
                                    "issue_id": issue["id"],
                                    "state": (issue.get("state") or {}).get("name", ""),
                                    "completed": bool(completed),
                                },
                                tags=[team["key"]] + labels,
                            ))

                            assignee = issue.get("assignee")
                            if assignee and assignee["id"] not in seen_users:
                                seen_users[assignee["id"]] = assignee["name"] or assignee["displayName"]
                                nodes.append(EngramNode(
                                    type=NodeType.person,
                                    label=assignee["name"] or assignee["displayName"],
                                    summary=f"Linear user on {team['name']}",
                                    source="linear",
                                    source_url="",
                                    content={"user_id": assignee["id"], "team": team["name"]},
                                    tags=[team["key"], "linear-user"],
                                ))

                        page_info = issues_data.get("pageInfo", {})
                        has_more = bool(page_info.get("hasNextPage")) if page_info else False
                        cursor = (page_info or {}).get("endCursor")

            logger.info(f"Linear: fetched {len(nodes)} items from {len(teams)} teams")
            return nodes
        except Exception as e:
            logger.error(f"Linear integration failed: {e}")
            return []
