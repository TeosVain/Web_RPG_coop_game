import random
from typing import Tuple, List
from collections import deque


def roll_dice(sides: int = 20) -> int:
    """Бросок кубика d{sides}."""
    return random.randint(1, sides)


def get_ability_modifier(value: int) -> int:
    """Получить модификатор характеристики."""
    return (value - 10) // 2


def is_adjacent(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
    dx = abs(pos1[0] - pos2[0])
    dy = abs(pos1[1] - pos2[1])
    return dx <= 1 and dy <= 1


CELL_SIZE_FT = 5  # 1 клетка = 5 футов

def available_moves(session_state, creature_id: int) -> List[Tuple[int, int]]:
    creature = session_state.creatures.get(creature_id)
    if not creature or not creature.is_alive or creature.speed is None:
        return []
    max_distance = max(1, creature.speed // CELL_SIZE_FT)
    start = creature.position
    visited = set([start])
    result = []
    max_x, max_y = session_state.map_data.map_size
    # Занятые клетки других существ
    occupied = {c.position for c in session_state.creatures.values() if c.is_alive and c.id != creature_id}
    # BFS очередь: (позиция, дистанция)
    queue = deque([(start, 0)])
    while queue:
        (x, y), dist = queue.popleft()
        if dist >= max_distance:
            continue
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < max_x and 0 <= ny < max_y and (nx, ny) not in visited:
                visited.add((nx, ny))
                if (nx, ny) not in occupied:
                    result.append((nx, ny))
                    queue.append(((nx, ny), dist + 1))
                else:
                    # Можно пройти мимо, но не добавить в результат
                    queue.append(((nx, ny), dist + 1))
    return result


def move_creature(session_state, creature_id: int, new_pos: Tuple[int, int]) -> bool:
    creature = session_state.creatures.get(creature_id)
    if not creature or not creature.is_alive:
        return False
    if new_pos in available_moves(session_state, creature_id):
        creature.position = new_pos
        return True
    return False


def attack(session_state, attacker_id: int, target_id: int) -> dict:
    """
    Выполняет атаку и возвращает подробный результат:
    {
        "success": bool,
        "attack_roll": int,
        "attack_bonus": int,
        "total_attack": int,
        "damage_roll": int,
        "total_damage": int,
        "reason": str  # причина неудачи, если success == False
    }
    """
    attacker = session_state.creatures.get(attacker_id)
    target = session_state.creatures.get(target_id)

    if not attacker or not target:
        return {"success": False, "reason": "invalid_attacker_or_target"}

    if not attacker.is_alive or not target.is_alive:
        return {"success": False, "reason": "dead_attacker_or_target"}

    if not is_adjacent(attacker.position, target.position):
        return {"success": False, "reason": "target_not_adjacent"}

    # Бросок атаки d20
    attack_roll = roll_dice(20)
    attack_bonus = get_ability_modifier(attacker.abilities.get('strength', 0))
    total_attack = attack_roll + attack_bonus

    result = {
        "success": False,
        "attack_roll": attack_roll,
        "attack_bonus": attack_bonus,
        "total_attack": total_attack,
        "damage_roll": 0,
        "total_damage": 0,
        "reason": None
    }

    if total_attack >= target.armor_class:
        # Успешная атака
        damage_roll = roll_dice(attacker.attack or 6)
        total_damage = damage_roll + attack_bonus
        target.current_hp -= total_damage
        if target.current_hp <= 0:
            target.is_alive = False
            target.current_hp = 0
        result.update({
            "success": True,
            "damage_roll": damage_roll,
            "total_damage": total_damage,
        })
    else:
        # Промах
        result["reason"] = "attack_missed"

    return result