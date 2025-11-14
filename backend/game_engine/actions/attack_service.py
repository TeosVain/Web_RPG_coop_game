from typing import Dict, Any

from game_engine.actions.utils_service import roll_dice, get_ability_modifier
from game_engine.actions.validators import (
    validate_exists, validate_alive, validate_is_in_range,
    validate_turn_owner, validate_self_target,
    validate_action_point,
)
from game_engine.actions.base_action import BaseAction


def attack(session_state, attacker_id: int, target_id: int, cost: int) -> dict:
    """
    Выполняет атаку и возвращает подробный результат:
    {
        "valid": bool,  # валидность действия (прошли ли все проверки)
        "success": bool,
        "attack_roll": int,
        "attack_bonus": int,
        "total_attack": int,
        "damage_roll": int,
        "total_damage": int,
        "target_current_hp": int,
        "cur_action_point": int,
        "reason": str  # причина неудачи, если success == False
    }
    """
    attacker = session_state.creatures.get(attacker_id)
    target = session_state.creatures.get(target_id)
    attack_roll = roll_dice(20)
    attack_bonus = get_ability_modifier(attacker.abilities.get('strength', 0))
    total_attack = attack_roll + attack_bonus
    attacker.cur_action_point -= cost
    result = {
        "valid": True,
        "success": False,
        "attack_roll": attack_roll,
        "attack_bonus": attack_bonus,
        "total_attack": total_attack,
        "damage_roll": 0,
        "total_damage": 0,
        "target_current_hp": target.current_hp,
        "cur_action_point": {attacker.cur_action_point},
        "reason": None,
    }

    if total_attack >= target.armor_class:
        # Успешная атака
        damage_roll = roll_dice(attacker.attack or 6)
        total_damage = damage_roll + attack_bonus
        target.current_hp -= total_damage
        if target.current_hp <= 0:
            target.is_alive = False
            target.current_hp = 0
            order = session_state.initiative_order
            if order.index(attacker_id) > order.index(target_id):
                session_state.current_turn_index -= 1
            session_state.initiative_order.remove(target_id)
        result.update({"target_current_hp": target.current_hp})
        result.update({
            "success": True,
            "damage_roll": damage_roll,
            "total_damage": total_damage,
        })
    else:
        # Промах
        result["reason"] = "attack_missed"

    return result


class AttackAction(BaseAction):
    def __init__(self, session, data):
        super().__init__(session, data)
        self.validators = [
            lambda s, d: validate_exists(s, d["attacker_id"]),
            lambda s, d: validate_alive(s, d["attacker_id"]),
            lambda s, d: validate_exists(s, d["target_id"]),
            lambda s, d: validate_alive(s, d["target_id"]),
            lambda s, d: validate_is_in_range(s, d["attacker_id"], d["target_id"]),
            lambda s, d: validate_turn_owner(s, d["attacker_id"]),
            lambda s, d: validate_self_target(s, d["attacker_id"], d["target_id"]),
            lambda s, d: validate_action_point(s, d["attacker_id"], d["cost"]),
        ]
    
    def perform_action(self) -> Dict[str, Any]:
        attacker_id = self.data["attacker_id"]
        target_id = self.data["target_id"]
        cost = self.data["cost"]
        return attack(self.session, attacker_id, target_id, cost)