from django.db import models

from config.utils import (
    validate_abilities, default_base_abilities
)
from config.constants import DIE_CHOICES


class Monster(models.Model):
    name = models.CharField(max_length=100, verbose_name="Имя персонажа")
    abilities = models.JSONField(
        default=default_base_abilities,
        verbose_name="Базовые характеристики",
        validators=[validate_abilities]
    )
    armor_class = models.PositiveSmallIntegerField(default=10, verbose_name="Класс брони")
    initiative = models.SmallIntegerField(default=0, verbose_name="Инициатива")
    challenge_rating = models.DecimalField(
        max_digits=4, decimal_places=2,
        default=0.25, verbose_name="Рейтинг опасности (CR)"
    )
    speed = models.PositiveSmallIntegerField(default=30, verbose_name="Скорость (футов)")
    hit_points = models.IntegerField(default=1, verbose_name="Хиты")
    attack = models.PositiveSmallIntegerField(
        choices=DIE_CHOICES,
        default=8,
        verbose_name="Кость атаки"
    )
    attack_range = models.PositiveSmallIntegerField(default=1, verbose_name="Дальность атаки (клеток)")
    sprite = models.ImageField(upload_to='monsters/', null=True, blank=True)

    class Meta:
        verbose_name = "Монстр"
        verbose_name_plural = "Монстры"

    def __str__(self):
        return f"{self.name}"
