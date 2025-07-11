from dataclasses import dataclass, field
from typing import Dict

from creature_data import HeroData, MonsterData
from maps_data import MapData, TerrainData, ObjectData
from player_data import PlayerData


@dataclass
class SessionState:
    session_id: int
    map_data: MapData
    players: Dict[int, PlayerData] = field(default_factory=dict)  # для каждой сессии будет создаваться свой словарь игроков
    heroes: Dict[int, HeroData] = field(default_factory=dict) # для каждой сессии будет создаваться свой словарь героев
    monsters: Dict[int, MonsterData] = field(default_factory=dict)
    terrains: Dict[int, TerrainData] = field(default_factory=dict)
    objects: Dict[int, ObjectData] = field(default_factory=dict)