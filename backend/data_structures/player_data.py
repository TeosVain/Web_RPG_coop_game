from dataclasses import dataclass

from data_structures.creature_data import CreatureData

# Пока не используется
@dataclass
class PlayerData:
    id: int
    name: str
    hero: CreatureData | None = None
    is_ready: bool = False
    connection_id: str | None = None