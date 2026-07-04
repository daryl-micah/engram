import logging

from app.agents.base import BaseAgent
from app.services.cognee_client import CogneeClient
from app.models.nodes import QueryResponse, EngramNode

logger = logging.getLogger(__name__)


class QueryAgent(BaseAgent):
    def __init__(self, cognee: CogneeClient | None = None):
        super().__init__()
        self.cognee = cognee or CogneeClient()

    async def run(self, question: str) -> QueryResponse:
        nodes = await self.cognee.recall(query=question)
        nodes.sort(key=lambda n: self._relevance(n, question), reverse=True)
        top_nodes = nodes[:5]

        answer = self._synthesize(question, top_nodes)

        return QueryResponse(answer=answer, source_nodes=top_nodes)

    def _relevance(self, node: EngramNode, query: str) -> float:
        q = query.lower()
        score = 0.0
        if q in node.label.lower():
            score += 3.0
        if q in node.summary.lower():
            score += 2.0
        if any(q in tag.lower() for tag in node.tags):
            score += 1.5
        return score

    def _synthesize(self, question: str, nodes: list[EngramNode]) -> str:
        if not nodes:
            return "No relevant memories found. Try a different question."

        parts = [f"Based on {len(nodes)} relevant memory nodes:"]
        for n in nodes:
            parts.append(f"- [{n.type.value}] {n.label}: {n.summary} ({n.source})")
        parts.append(f"\nQuestion: {question}")
        return "\n".join(parts)
