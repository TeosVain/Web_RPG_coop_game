from dataclasses import dataclass

from creature_data import HeroData


@dataclass
class PlayerData:
    id: int
    name: str
    hero: HeroData
    is_ready: bool = False
    connection_id: str | None = None