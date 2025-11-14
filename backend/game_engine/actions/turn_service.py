from typing import Any, Dict

from game_engine.actions.validators import validate_exists, validate_alive, validate_turn_owner
from game_engine.actions.base_action import BaseAction


def end_turn(session):
    """Изменяет состояние сессии: переход к следующему ходу/раунду"""
    session.current_turn_index += 1
    new_round = False

    if session.current_turn_index >= len(session.initiative_order):
        session.current_turn_index = 0
        session.round += 1
        new_round = True

    current_creature_id = session.initiative_order[session.current_turn_index]
    creature = session.creatures.get(current_creature_id)
    creature.cur_move_point = creature.move_point
    creature.cur_action_point = creature.action_point
    return {
        "valid": True,
        "round": session.round,
        "turn_index": session.current_turn_index,
        "creature_id": current_creature_id,
        "new_round": new_round,
        "player_id": creature.player_id,
    }


class EndTurnAction(BaseAction):
    def __init__(self, session, data):
        super().__init__(session, data)
        self.validators = [
            lambda s, d: validate_exists(s, d["actor_id"]),
            lambda s, d: validate_alive(s, d["actor_id"]),
            lambda s, d: validate_turn_owner(s, d["actor_id"]),
        ]

    def perform_action(self) -> Dict[str, Any]:
        return end_turn(self.session)