from dataclasses import dataclass, field
from typing import Dict, List

from data_structures.creature_data import CreatureData
from data_structures.maps_data import MapData
# from data_structures.player_data import PlayerData


@dataclass
class SessionState:
    session_id: int
    map_data: MapData
    # players: Dict[int, PlayerData] = field(default_factory=dict)  # для каждой сессии будет создаваться свой словарь игроков
    creatures: Dict[int, CreatureData] = field(default_factory=dict)
    initiative_order: List[int] = field(default_factory=list)   # ID существ по порядку инициативы
    current_turn_index: int = 0
    round: int = 1

    @property
    def current_creature_id(self):
        if not self.initiative_order:
            return None
        return self.initiative_order[self.current_turn_index]
