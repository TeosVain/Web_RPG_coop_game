from dataclasses import dataclass, field
from typing import Dict

from data_structures.creature_data import CreatureData
from data_structures.maps_data import MapData
from data_structures.player_data import PlayerData


@dataclass
class SessionState:
    session_id: int
    map_data: MapData
    # players: Dict[int, PlayerData] = field(default_factory=dict)  # для каждой сессии будет создаваться свой словарь игроков
    creatures: Dict[int, CreatureData] = field(default_factory=dict)
