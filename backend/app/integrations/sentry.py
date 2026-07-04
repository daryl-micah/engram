import logging
import re

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

_GITHUB_ISSUE_RE = re.compile(r"github\.com/([^/]+/[^/]+)/issues/(\d+)")
_STACK_TRACE_RE = re.compile(r'^\s*(?:at |File |")?([^("]+?)\((:?\d+)\)', re.MULTILINE)


class SentryIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.token = self._cred("token", settings.sentry_token)
        self.org = self._cred("org", settings.sentry_org)
        self.project = self._cred("project", settings.sentry_project)

    def _extract_stack_trace_summary(self, issue: dict) -> str:
        metadata = issue.get("metadata", {})
        if metadata.get("type") == "stacktrace":
            entries = metadata.get("entries", [])
            for entry in entries:
                frames = (entry.get("data", {}) if isinstance(entry, dict) else {}).get("frames", []) or \
                         entry.get("frames", []) if isinstance(entry, dict) else []
                if frames:
                    frame = frames[0]
                    return f"{frame.get('filename', '')}:{frame.get('lineno', 0)} in {frame.get('function', '')}"
        value = metadata.get("value", "")
        if value:
            return value[:200]
        culprit = issue.get("culprit", "")
        if culprit:
            return culprit
        return ""

    def _find_github_issues(self, issue: dict) -> list[dict]:
        links = []
        title = issue.get("title", "")
        short_id = issue.get("shortId", "")
        for match in _GITHUB_ISSUE_RE.finditer(title + " " + short_id + " " + str(issue.get("metadata", {}))):
            links.append({"repo": match.group(1), "number": int(match.group(2))})

        for url_field in ["github_url", "github_link"]:
            val = issue.get("metadata", {}).get(url_field, "")
            if val:
                m = _GITHUB_ISSUE_RE.search(val)
                if m:
                    links.append({"repo": m.group(1), "number": int(m.group(2))})
        return links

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
                    level = issue.get("level", "error")
                    count = issue.get("count", 0)
                    first_seen = issue.get("firstSeen", "")
                    last_seen = issue.get("lastSeen", "")
                    status = issue.get("status", "unresolved")
                    is_resolved = status in ("resolved", "resolvedInNextRelease")

                    stack_trace = self._extract_stack_trace_summary(issue)
                    summary = stack_trace or issue.get("culprit", "") or label
                    summary = f"{summary} — {count} occurrences | last seen: {last_seen}"

                    github_links = self._find_github_issues(issue)

                    nodes.append(EngramNode(
                        type=NodeType.bug,
                        label=label,
                        summary=summary,
                        source="sentry",
                        source_url=f"https://sentry.io/organizations/{self.org}/issues/{issue['id']}/",
                        content={
                            "issue_id": issue["id"],
                            "level": level,
                            "count": count,
                            "first_seen": first_seen,
                            "last_seen": last_seen,
                            "culprit": issue.get("culprit", ""),
                            "project": self.project,
                            "org": self.org,
                            "status": status,
                            "is_resolved": is_resolved,
                            "stack_trace_summary": stack_trace,
                            "github_issues": github_links,
                        },
                        tags=[level, self.project, "sentry"],
                    ))

                    if is_resolved:
                        fix_label = f"Fix: {label}"
                        nodes.append(EngramNode(
                            type=NodeType.fix,
                            label=fix_label[:80],
                            summary=f"Resolved in Sentry: {label} — {summary}",
                            source="sentry",
                            source_url=f"https://sentry.io/organizations/{self.org}/issues/{issue['id']}/",
                            content={
                                "issue_id": issue["id"],
                                "level": level,
                                "count": count,
                                "project": self.project,
                                "org": self.org,
                                "resolved_issue": label,
                                "github_issues": github_links,
                            },
                            tags=["resolved", self.project, "sentry"],
                        ))

            logger.info(f"Sentry: fetched {len(nodes)} issues from {self.org}/{self.project}")
            return nodes
        except Exception as e:
            logger.error(f"Sentry integration failed: {e}")
            return []
