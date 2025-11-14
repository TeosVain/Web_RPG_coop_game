import heapq
from typing import Any, Dict, Tuple, List

from game_engine.actions.validators import (
    validate_exists, validate_alive, validate_turn_owner,
    validate_move_point
)
from game_engine.actions.base_action import BaseAction
from game_engine.engine_constants import CELL_SIZE_FT


def available_moves(session, creature_id: int) -> List[Tuple[int, int]]:
    creature = session.creatures.get(creature_id)
    max_distance = max(1, creature.speed // CELL_SIZE_FT)
    start = creature.position
    max_x, max_y = session.map_data.map_size
    blocked = set(session.map_data.blocked_tiles)
    #terrain_costs = session_state.map_data.terrain_costs
    distances = {start: 0}
    result_list = []
    pq = [(0, start)]
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    while pq:
        cost, (x, y) = heapq.heappop(pq)
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < max_x and 0 <= ny < max_y):
                continue
            if (nx, ny) in blocked:
                continue
            #cell_cost = terrain_costs.get((nx, ny), 1) # TODO: Реализовать учет стоимости перемещения по типу местности
            cell_cost = 1  # Пока что все клетки имеют стоимость 1
            new_cost = cost + cell_cost
            if new_cost > max_distance:
                continue
            if (nx, ny) not in distances or new_cost < distances[(nx, ny)]:
                distances[(nx, ny)] = new_cost
                heapq.heappush(pq, (new_cost, (nx, ny)))
    for pos in distances:
        if pos != start:
            result_list.append(pos)
    result = {
        "valid": True,
        "current_position": start,
        "available_positions": result_list
    }
    return result


def move_creature(session, creature_id: int, new_pos: Tuple[int, int], cost) -> bool:
    creature = session.creatures.get(creature_id)
    result = {
        "valid": False,
        "start_position": creature.position,
        "new_position": creature.position,
        "reason": None
    }
    if new_pos in available_moves(session, creature_id)["available_positions"]:
        creature.cur_move_point -= cost
        session.map_data.blocked_tiles.remove(creature.position)
        creature.position = new_pos
        session.map_data.blocked_tiles.append(new_pos)
        result["valid"] = True
        result["new_position"] = new_pos
        result["cur_move_point"] = creature.cur_move_point
        return result
    result["reason"] = "Too far or blocked"
    return result


class AvailableMovesAction(BaseAction):
    def __init__(self, session, data):
        super().__init__(session, data)
        self.validators = [
            lambda s, d: validate_exists(s, d["creature_id"]),
            lambda s, d: validate_alive(s, d["creature_id"]),
            lambda s, d: validate_turn_owner(s, d["creature_id"]),
        ]

    def perform_action(self) -> Dict[str, Any]:
        creature_id = self.data["creature_id"]
        return available_moves(self.session, creature_id)


class MoveAction(BaseAction):
    def __init__(self, session, data):
        super().__init__(session, data)
        self.validators = [
            lambda s, d: validate_exists(s, d["creature_id"]),
            lambda s, d: validate_alive(s, d["creature_id"]),
            lambda s, d: validate_turn_owner(s, d["creature_id"]),
            lambda s, d: validate_move_point(s, d["creature_id"], d["cost"]),
        ]

    def perform_action(self) -> Dict[str, Any]:
        creature_id = self.data["creature_id"]
        new_pos = tuple(self.data["position"])
        cost = self.data["cost"]
        return move_creature(self.session, creature_id, new_pos, cost)