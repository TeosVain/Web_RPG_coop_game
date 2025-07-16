from dataclasses import dataclass
from typing import Tuple


@dataclass
class CreatureData:
    id: int
    name: str
    position: Tuple[int, int]
    current_hp: int


@dataclass
class HeroData(CreatureData):
    player_id: int
    is_alive: bool = True


@dataclass
class MonsterData(CreatureData):
    is_alive: bool = True
