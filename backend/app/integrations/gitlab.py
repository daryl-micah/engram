import logging

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)


class GitLabIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.gitlab_token)
        self.url = self._cred("url", settings.gitlab_url)

    async def fetch(self) -> list[EngramNode]:
        try:
            import gitlab

            gl = gitlab.Gitlab(self.url, private_token=self.token)
            gl.auth()

            nodes = []
            seen_users = {}
            projects = gl.projects.list(membership=True, sort="updated", order_by="updated_at", per_page=5)

            for project in projects:
                try:
                    proj = gl.projects.get(project.id)

                    for issue in proj.issues.list(state="all", sort="updated", order_by="updated_at", per_page=10):
                        labels = issue.labels or []
                        node_type = (
                            NodeType.bug if "bug" in [lb.lower() for lb in labels]
                            else NodeType.feature
                        )
                        label = issue.title
                        if issue.assignee:
                            uname = issue.assignee["username"]
                            if uname not in seen_users:
                                seen_users[uname] = True
                                nodes.append(EngramNode(
                                    type=NodeType.person,
                                    label=uname,
                                    summary=f"GitLab assignee on {project.path_with_namespace}",
                                    source="gitlab",
                                    source_url=f"{self.url}/{uname}",
                                    content={"project": project.path_with_namespace},
                                    tags=[project.path_with_namespace, "gitlab-user"],
                                ))
                        nodes.append(EngramNode(
                            type=node_type,
                            label=label,
                            summary=(issue.description or "")[:200],
                            source="gitlab",
                            source_url=issue.web_url,
                            content={
                                "project": project.path_with_namespace,
                                "state": issue.state,
                                "number": issue.iid,
                                "assignee": getattr(issue.assignee, "username", "") if issue.assignee else "",
                            },
                            tags=labels,
                        ))

                    for mr in proj.mergerequests.list(state="all", sort="updated", order_by="updated_at", per_page=10):
                        is_fix = "fix" in (mr.title or "").lower()
                        node_type = NodeType.fix if is_fix else NodeType.feature
                        labels = mr.labels or []
                        if mr.author:
                            uname = mr.author["username"]
                            if uname not in seen_users:
                                seen_users[uname] = True
                                nodes.append(EngramNode(
                                    type=NodeType.person,
                                    label=uname,
                                    summary=f"GitLab MR author on {project.path_with_namespace}",
                                    source="gitlab",
                                    source_url=f"{self.url}/{uname}",
                                    content={"project": project.path_with_namespace},
                                    tags=[project.path_with_namespace, "gitlab-user"],
                                ))
                        nodes.append(EngramNode(
                            type=node_type,
                            label=mr.title,
                            summary=(mr.description or "")[:200],
                            source="gitlab",
                            source_url=mr.web_url,
                            content={
                                "project": project.path_with_namespace,
                                "state": mr.state,
                                "number": mr.iid,
                                "author": getattr(mr.author, "username", "") if mr.author else "",
                            },
                            tags=labels,
                        ))
                except Exception as e:
                    logger.warning(f"GitLab: failed to fetch from {project.path_with_namespace}: {e}")
                    continue

            logger.info(f"GitLab: fetched {len(nodes)} items from {len(projects)} projects")
            return nodes
        except Exception as e:
            logger.error(f"GitLab integration failed: {e}")
            return []
