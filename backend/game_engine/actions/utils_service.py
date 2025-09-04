import random


def roll_dice(sides: int = 20) -> int:
    """Бросок кубика d{sides}."""
    return random.randint(1, sides)


def get_ability_modifier(value: int) -> int:
    """Получить модификатор характеристики."""
    return (value - 10) // 2
