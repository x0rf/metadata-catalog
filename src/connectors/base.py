from abc import ABC, abstractmethod


class BaseConnector(ABC):
    """Общий интерфейс коннекторов."""

    def __init__(self, source):
        self.source = source
        self.source_id = source["id"]
        self.source_type = source["type"]
        self.path = source["path"]

    @abstractmethod
    def scan(self):
        """Вернуть метаданные источника в согласованном формате."""
        raise NotImplementedError
