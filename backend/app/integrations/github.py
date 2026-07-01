import logging

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class GitHubIntegration(BaseIntegration):
    def __init__(self):
        self.token = settings.github_token

    async def fetch(self) -> list[EngramNode]:
        try:
            from github import Github
            g = Github(self.token)
            nodes = []

            for repo in g.get_user().get_repos(type="owner", sort="updated", direction="desc"):
                if repo.fork:
                    continue

                for issue in repo.get_issues(state="all", sort="updated", direction="desc")[:10]:
                    node_type = NodeType.bug if "bug" in (issue.labels and [l.name for l in issue.labels]) else NodeType.feature
                    nodes.append(EngramNode(
                        type=node_type,
                        label=issue.title,
                        summary=(issue.body or "")[:200],
                        source="github",
                        source_url=issue.html_url,
                        content={"repo": repo.full_name, "state": issue.state, "number": issue.number},
                        tags=[l.name for l in issue.labels] if issue.labels else [],
                    ))

                for pr in repo.get_pulls(state="all", sort="updated", direction="desc")[:10]:
                    nodes.append(EngramNode(
                        type=NodeType.fix if "fix" in (pr.title or "").lower() or "bug" in (pr.body or "").lower() else NodeType.feature,
                        label=pr.title,
                        summary=(pr.body or "")[:200],
                        source="github",
                        source_url=pr.html_url,
                        content={"repo": repo.full_name, "state": pr.state, "number": pr.number, "author": pr.user.login},
                        tags=[l.name for l in pr.labels] if pr.labels else [],
                    ))

                break

            logger.info(f"GitHub: fetched {len(nodes)} items from {repo.full_name}")
            return nodes
        except Exception as e:
            logger.error(f"GitHub integration failed: {e}")
            return []
