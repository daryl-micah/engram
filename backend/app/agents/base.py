from abc import ABC, abstractmethod
from app.config import settings


class BaseAgent(ABC):
    def __init__(self):
        self.mock_mode = settings.mock_mode

    @abstractmethod
    async def run(self) -> None:
        ...
