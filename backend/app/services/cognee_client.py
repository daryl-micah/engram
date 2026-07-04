import logging
from datetime import datetime, timedelta
from uuid import uuid4

from app.config import settings
from app.models.nodes import EngramNode, EdgeDefinition

logger = logging.getLogger(__name__)


class CogneeClient:
    def __init__(self):
        self._nodes: dict[str, EngramNode] = {}
        self._edges: list[EdgeDefinition] = []
        self._is_initialized = False
        self._cognee_available = False

    async def initialize(self):
        if settings.mock_mode:
            logger.info("Cognee client initialized in MOCK mode (in-memory store)")
            self._is_initialized = True
            return

        try:
            import cognee
            await cognee.init(database_url=settings.database_url)
            self._cognee_available = True
            self._is_initialized = True
            logger.info("Cognee connected to Postgres")
        except ImportError:
            logger.warning("cognee package not installed, falling back to in-memory store")
            self._is_initialized = True
        except Exception as e:
            logger.warning(f"Cognee init failed ({e}), falling back to in-memory store")
            self._is_initialized = True

    async def remember(self, node: EngramNode) -> str:
        if not self._is_initialized:
            await self.initialize()

        # UUID suffix: stable across restarts and never collides after
        # forget/merge frees up counter values (unlike len()+hash()).
        node_id = node.id or f"{node.type.value}-{uuid4().hex[:12]}"
        node.id = node_id

        if self._cognee_available:
            try:
                import cognee
                await cognee.add(
                    f"[{node.type.value}] {node.label}\n\n{node.summary}",
                    metadata={
                        "id": node_id,
                        "type": node.type.value,
                        "label": node.label,
                        "source": node.source,
                        "source_url": node.source_url,
                        "tags": node.tags,
                        "created_at": node.created_at.isoformat() if node.created_at else None,
                    },
                )
                logger.debug(f"cognee.add: {node_id}")
            except Exception as e:
                logger.warning(f"cognee.add failed, storing in-memory: {e}")

        self._nodes[node_id] = node
        return node_id

    async def recall(self, query: str = "", node_type: str | None = None, max_age_days: int | None = None) -> list[EngramNode]:
        if self._cognee_available and query:
            try:
                import cognee
                cognee_results = await cognee.search(query)
                if cognee_results:
                    logger.info(f"cognee.search returned {len(cognee_results)} results")
            except Exception as e:
                logger.warning(f"cognee.search failed, falling back: {e}")

        results = list(self._nodes.values())

        if node_type:
            results = [n for n in results if n.type.value == node_type]

        if max_age_days:
            cutoff = datetime.utcnow() - timedelta(days=max_age_days)
            results = [n for n in results if n.created_at and n.created_at >= cutoff]

        if query:
            q = query.lower()
            results = [n for n in results if q in n.label.lower() or q in n.summary.lower() or q in " ".join(n.tags).lower()]

        return results

    async def improve(self, source_id: str, target_id: str, relationship: str, weight: float = 1.0):
        edge = EdgeDefinition(source_id=source_id, target_id=target_id, relationship=relationship, weight=weight)
        self._edges.append(edge)
        logger.debug(f"improved: {source_id} --[{relationship}]--> {target_id}")

    async def forget(self, older_than_days: int = 30):
        cutoff = datetime.utcnow() - timedelta(days=older_than_days)
        stale_ids = [nid for nid, n in self._nodes.items() if n.created_at and n.created_at < cutoff]

        for nid in stale_ids:
            del self._nodes[nid]
        self._edges = [e for e in self._edges if e.source_id not in stale_ids and e.target_id not in stale_ids]

        if stale_ids:
            logger.info(f"forgot {len(stale_ids)} stale nodes older than {older_than_days} days")
        return stale_ids

    async def get_graph(self) -> tuple[list[EngramNode], list[EdgeDefinition]]:
        return list(self._nodes.values()), list(self._edges)

    async def merge_duplicates(self, threshold: float = 0.8):
        seen: dict[str, str] = {}
        to_remove: set[str] = set()
        merge_edges: list[EdgeDefinition] = []

        for nid, node in self._nodes.items():
            key = f"{node.type.value}:{node.label.lower()}"
            if key in seen:
                to_remove.add(nid)
                merge_edges.append(EdgeDefinition(
                    source_id=nid, target_id=seen[key],
                    relationship="duplicate_of", weight=threshold,
                ))
            else:
                seen[key] = nid

        for nid in to_remove:
            del self._nodes[nid]
        self._edges = [e for e in self._edges if e.source_id not in to_remove and e.target_id not in to_remove]
        self._edges.extend(merge_edges)

        if to_remove:
            logger.info(f"merged {len(to_remove)} duplicate nodes")

    async def stats(self):
        node_counts: dict[str, int] = {}
        for n in self._nodes.values():
            node_counts[n.type.value] = node_counts.get(n.type.value, 0) + 1
        cutoff = datetime.utcnow() - timedelta(days=30)
        stale_count = sum(1 for n in self._nodes.values() if n.created_at and n.created_at < cutoff)
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "node_counts": node_counts,
            "stale_count": stale_count,
        }
