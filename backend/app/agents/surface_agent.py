import logging

from app.agents.base import BaseAgent
from app.services.cognee_client import CogneeClient

logger = logging.getLogger(__name__)


class SurfaceAgent(BaseAgent):
    def __init__(self, cognee: CogneeClient | None = None):
        super().__init__()
        self.cognee = cognee or CogneeClient()

    async def run(self, older_than_days: int = 30) -> dict:
        results = {}

        await self.cognee.merge_duplicates()
        results["merged"] = True

        stale_ids = await self.cognee.forget(older_than_days=older_than_days)
        results["forgotten"] = len(stale_ids)

        # Fetch the surviving nodes *after* merge/forget so relatedness edges
        # never point at nodes that were just removed.
        nodes, _ = await self.cognee.get_graph()
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                score = self._relatedness(a, b)
                if score > 0.5:
                    await self.cognee.improve(
                        source_id=a.id, target_id=b.id,
                        relationship=self._rel_type(a, b),
                        weight=score,
                    )

        results["nodes_processed"] = len(nodes)
        logger.info(f"Surface agent run complete: {results}")
        return results

    def _relatedness(self, a, b) -> float:
        score = 0.0
        shared_tags = set(a.tags) & set(b.tags)
        score += len(shared_tags) * 0.15

        a_words = set(a.label.lower().split()) | set(a.summary.lower().split())
        b_words = set(b.label.lower().split()) | set(b.summary.lower().split())
        overlap = len(a_words & b_words)
        if overlap:
            score += overlap * 0.1

        return min(score, 1.0)

    def _rel_type(self, a, b) -> str:
        pairs = {
            ("Bug", "Fix"): "resolved_by",
            ("Fix", "Bug"): "resolves",
            ("Feature", "Bug"): "exposes",
            ("Bug", "Feature"): "affected_by",
            ("Decision", "Feature"): "led_to",
            ("Feature", "Decision"): "motivated",
            ("Person", "Fix"): "authored",
            ("Fix", "Person"): "was_authored_by",
        }
        return pairs.get((a.type.value, b.type.value), "related_to")
