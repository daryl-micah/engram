import logging

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


# Number of most-recently-updated owner repos to pull from per fetch.
MAX_REPOS = 5


class GitHubIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.github_token)

    async def fetch(self) -> list[EngramNode]:
        try:
            from github import Github
            g = Github(self.token)
            nodes = []
            repos_scanned = 0

            for repo in g.get_user().get_repos(type="owner", sort="updated", direction="desc"):
                if repo.fork:
                    continue
                if repos_scanned >= MAX_REPOS:
                    break
                repos_scanned += 1

                for issue in repo.get_issues(state="all", sort="updated", direction="desc")[:10]:
                    label_names = [l.name.lower() for l in issue.labels] if issue.labels else []
                    node_type = NodeType.bug if "bug" in label_names else NodeType.feature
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

            logger.info(f"GitHub: fetched {len(nodes)} items from {repos_scanned} repo(s)")
            return nodes
        except Exception as e:
            logger.error(f"GitHub integration failed: {e}")
            return []
