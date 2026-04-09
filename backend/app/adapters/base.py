from abc import ABC, abstractmethod

from app.models.schemas import IncomingMessage, BotResponse


class BaseAdapter(ABC):
    @abstractmethod
    async def send_response(self, user_id: str, response: BotResponse) -> None:
        pass

    @abstractmethod
    def parse_incoming(self, raw_data: dict) -> IncomingMessage:
        pass
