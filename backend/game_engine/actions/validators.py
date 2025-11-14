import math


def validate_exists(session, creature_id: int) -> dict:
    creature = session.creatures.get(creature_id)
    if not creature:
        return {"valid": False, "code": "creature_not_found"}
    return {"valid": True}


def validate_is_in_range(session, creature_id, target_id) -> bool:
    creature = session.creatures.get(creature_id)
    target = session.creatures.get(target_id)
    creature_pos = creature.position
    target_pos = target.position
    available_range = creature.attack_range
    dx = abs(creature_pos[0] - target_pos[0])
    dy = abs(creature_pos[1] - target_pos[1])
    range = math.sqrt(dx**2 + dy**2)
    in_range = range <= available_range
    if not in_range:
        return {"valid": False, "code": "target_out_of_range"}
    return {"valid": True}


def validate_alive(session, creature_id: int) -> dict:
    creature = session.creatures.get(creature_id)
    if not creature.is_alive:
        return {"valid": False, "code": "creature_dead"}
    return {"valid": True}


def validate_turn_owner(session, creature_id: int) -> dict:
    current_id = session.initiative_order[session.current_turn_index]
    if creature_id != current_id:
        return {"valid": False, "code": "not_your_turn"}
    return {"valid": True}


def validate_self_target(session, creature_id: int, target_id: int) -> dict:
    if creature_id == target_id:
        return {"valid": False, "code": "cannot_target_self"}
    return {"valid": True}


def validate_action_point(session, creature_id: int, cost: int) -> dict:
    creature = session.creatures.get(creature_id)
    if creature.cur_action_point >= cost:
        return {"valid": True}
    return {"valid": False, "code": "not_enough_action_point"}


def validate_move_point(session, creature_id: int, cost: int) -> dict:
    creature = session.creatures.get(creature_id)
    if creature.cur_move_point >= cost:
        return {"valid": True}
    return {"valid": False, "code": "not_enough_move_point"}