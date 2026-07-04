import logging

import httpx

from app.integrations.base import BaseIntegration
from app.config import settings
from app.models.nodes import EngramNode, NodeType

logger = logging.getLogger(__name__)

DD_BASE = "https://api.datadoghq.com"


class DatadogIntegration(BaseIntegration):
    def __init__(self, creds: dict[str, str] | None = None):
        super().__init__(creds)
        self.api_key = self._cred("api_key", settings.datadog_api_key)
        self.app_key = self._cred("app_key", settings.datadog_app_key)
        self.monitor_tags = self._cred("monitor_tags", settings.datadog_monitor_tags)

    async def fetch(self) -> list[EngramNode]:
        if not self.api_key or not self.app_key:
            logger.warning("Datadog: api_key and app_key required, skipping")
            return []
        headers = {"DD-API-KEY": self.api_key, "DD-APPLICATION-KEY": self.app_key}
        nodes = []
        try:
            async with httpx.AsyncClient(base_url=DD_BASE, headers=headers) as client:
                await self._fetch_monitors(client, nodes)
                await self._fetch_incidents(client, nodes)
                await self._fetch_slos(client, nodes)
            logger.info(f"Datadog: fetched {len(nodes)} nodes")
            return nodes
        except Exception as e:
            logger.error(f"Datadog integration failed: {e}")
            return []

    async def _fetch_monitors(self, client: httpx.AsyncClient, nodes: list[EngramNode]) -> None:
        params = {"page_size": 100}
        resp = await client.get("/api/v1/monitor", params=params)
        resp.raise_for_status()
        for mon in resp.json():
            mon_tags = mon.get("tags", [])
            if self.monitor_tags:
                tag_filter = [t.strip() for t in self.monitor_tags.split(",")]
                if not any(t in mon_tags for t in tag_filter):
                    continue
            nodes.append(EngramNode(
                type=NodeType.convention,
                label=f"Datadog Monitor: {mon.get('name', 'Untitled')}",
                summary=(mon.get("message") or "")[:300],
                source="datadog",
                source_url=f"https://app.datadoghq.com/monitors/{mon['id']}",
                content={
                    "monitor_id": mon["id"],
                    "type": mon.get("type", ""),
                    "query": mon.get("query", ""),
                    "state": mon.get("overall_state", ""),
                    "tags": mon_tags,
                },
                tags=(mon_tags[:5] if mon_tags else []) + ["datadog-monitor"],
            ))

    async def _fetch_incidents(self, client: httpx.AsyncClient, nodes: list[EngramNode]) -> None:
        resp = await client.get(
            "/api/v2/incidents",
            params={"page[size]": 50, "sort": "-last_modified"},
        )
        if resp.status_code != 200:
            logger.warning(f"Datadog incidents API returned {resp.status_code}")
            return
        for inc in resp.json().get("data", []):
            attrs = inc.get("attributes", {})
            title = attrs.get("title", "Untitled")
            status = attrs.get("status", "")
            severity = attrs.get("severity", "")
            is_resolved = status in ("resolved", "completed")

            nodes.append(EngramNode(
                type=NodeType.bug,
                label=f"Datadog Incident: {title}",
                summary=attrs.get("content", "")[:300] or f"Severity {severity} incident",
                source="datadog",
                source_url=f"https://app.datadoghq.com/incidents/{inc['id']}",
                content={
                    "incident_id": inc["id"],
                    "status": status,
                    "severity": severity,
                    "detected": attrs.get("detected", ""),
                    "is_resolved": is_resolved,
                },
                tags=[s for s in (status, severity, "datadog-incident") if s],
            ))
            if is_resolved:
                nodes.append(EngramNode(
                    type=NodeType.fix,
                    label=f"Fix: {title}",
                    summary=f"Resolved in Datadog: {title}",
                    source="datadog",
                    source_url=f"https://app.datadoghq.com/incidents/{inc['id']}",
                    content={"incident_id": inc["id"], "resolved_incident": title},
                    tags=["resolved", "datadog-incident"],
                ))

    async def _fetch_slos(self, client: httpx.AsyncClient, nodes: list[EngramNode]) -> None:
        resp = await client.get("/api/v1/slo", params={"page_size": 50})
        if resp.status_code != 200:
            return
        for slo in resp.json().get("data", []):
            nodes.append(EngramNode(
                type=NodeType.convention,
                label=f"Datadog SLO: {slo.get('name', 'Untitled')}",
                summary=f"Target: {slo.get('target', 0)*100:.1f}% — {slo.get('description', '')}",
                source="datadog",
                source_url=f"https://app.datadoghq.com/slo/{slo['id']}",
                content={
                    "slo_id": slo["id"],
                    "target": slo.get("target"),
                    "timeframe": slo.get("timeframe", ""),
                    "tags": slo.get("tags", []),
                },
                tags=(slo.get("tags", [])[:3] if slo.get("tags") else []) + ["datadog-slo"],
            ))
