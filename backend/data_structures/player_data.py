from dataclasses import dataclass


# Пока не используется
@dataclass
class PlayerData:
    id: int
    name: str
    is_ready: bool = False
    connection_id: str | None = None