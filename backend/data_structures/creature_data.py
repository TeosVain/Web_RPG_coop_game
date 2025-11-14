from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class CreatureData:
    id: int
    name: str
    position: Tuple[int, int]
    current_hp: int
    is_alive: bool = True
    max_hp: Optional[int] = None
    armor_class: Optional[int] = None
    initiative: Optional[int] = None
    speed: Optional[int] = None
    attack: Optional[int] = None
    attack_range: Optional[int] = 1
    abilities: Optional[dict] = None
    player_id: Optional[int] = None
    move_point: Optional[int] = 1
    action_point: Optional[int] = 1
    cur_move_point: Optional[int] = 1
    cur_action_point: Optional[int] = 1
