import random

from django.core.exceptions import ValidationError
from config.constants import ABILITY_SCORES


def validate_abilities(value):
    if not isinstance(value, dict):
        raise ValidationError("Должен быть словарь.")

    for key in value:
        if key not in ABILITY_SCORES:
            raise ValidationError(f"Недопустимая характеристика: {key}")
        if not isinstance(value[key], int):
            raise ValidationError(f"Значение {key} должно быть целым числом.")
        if not (1 <= value[key] <= 30):
            raise ValidationError(f"Значение {key} должно быть от 1 до 30.")

def default_base_abilities():
    return dict(zip(ABILITY_SCORES, [15, 14, 13, 12, 10, 8]))

def roll_4d6_drop_lowest():
    """Бросает 4d6, отбрасывает минимум, возвращает сумму"""
    rolls = [random.randint(1, 6) for _ in range(4)]
    return sum(sorted(rolls)[1:])

def default_base_abilities():
    """Генерирует 6 случайных значений по правилам D&D"""
    rolls = [roll_4d6_drop_lowest() for _ in range(6)]
    random.shuffle(rolls)
    return dict(zip(ABILITY_SCORES, rolls))

def ability_score_to_modifier(score: int) -> int:
    """
    Преобразует значение характеристики в бонус (модификатор) по правилам D&D 5e.
    
    :param score: значение характеристики (обычно от 1 до 30)
    :return: бонус характеристики (модификатор)
    """
    return (score - 10) // 2
