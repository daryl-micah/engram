from abc import ABC, abstractmethod
from app.models.nodes import EngramNode


class BaseIntegration(ABC):
    @abstractmethod
    async def fetch(self) -> list[EngramNode]:
        ...
