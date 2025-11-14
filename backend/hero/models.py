from django.db import models
from django.utils.functional import cached_property
from django.contrib.auth import get_user_model

from config.utils import (
    validate_abilities, default_base_abilities
)
from config.constants import ABILITY_SCORES, DIE_CHOICES

User = get_user_model()


class Race(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название расы")
    description = models.TextField(verbose_name="Описание расы")
    ability_bonuses = models.JSONField(
        default=dict,
        verbose_name="Бонусы к характеристикам",
        validators=[validate_abilities]
    )
    # Пример: {"strength": 2, "dexterity": 1}
    speed = models.PositiveSmallIntegerField(default=30, verbose_name="Скорость (футов)")
    size = models.CharField(max_length=20, choices=[
        ('Small', 'Small'),
        ('Medium', 'Medium'),
        ('Large', 'Large'),
    ], default='Medium', verbose_name="Размер")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Раса"
        verbose_name_plural = "Расы"
        


class CharacterClass(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название класса")
    description = models.TextField(verbose_name="Описание класса", blank=True)
    hit_die = models.PositiveSmallIntegerField(
        choices=DIE_CHOICES,
        default=8,
        verbose_name="Кость хитов"
    )
    spellcasting = models.BooleanField(default=False, verbose_name="Есть ли заклинания")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Класс"
        verbose_name_plural = "Классы"


class Hero(models.Model):
    user = models.ForeignKey(User, related_name='heroes', on_delete=models.CASCADE, verbose_name="Игрок")
    name = models.CharField(max_length=100, verbose_name="Имя персонажа")
    race = models.ForeignKey('Race', on_delete=models.CASCADE, verbose_name="Раса")
    hero_class = models.ForeignKey('CharacterClass', on_delete=models.CASCADE, verbose_name="Класс")
    level = models.PositiveSmallIntegerField(default=1, verbose_name="Уровень")
    base_abilities = models.JSONField(
        default=default_base_abilities,
        verbose_name="Базовые характеристики",
        validators=[validate_abilities]
    )
    armor_class = models.PositiveSmallIntegerField(default=10, verbose_name="Класс брони")
    initiative = models.SmallIntegerField(default=0, verbose_name="Инициатива")
    attack = models.PositiveSmallIntegerField(
        choices=DIE_CHOICES,
        default=8,
        verbose_name="Кость атаки"
    )
    attack_range = models.PositiveSmallIntegerField(default=1, verbose_name="Дальность атаки (клеток)")
    sprite = models.ImageField(upload_to='heroes/', null=True, blank=True)


    @cached_property
    def abilities(self):
        """Вычисляет итоговые характеристики с учётом бонусов"""
        final = {key: self.base_abilities.get(key, 0) for key in ABILITY_SCORES}
        for ability in ABILITY_SCORES:
            final[ability] = (
                final.get(ability, 0)
                + self.race.ability_bonuses.get(ability, 0)
            )
        return final
    
    @cached_property
    def speed(self):
        """Возвращает скорость персонажа с учётом расы"""
        return self.race.speed

    @cached_property
    def hit_points(self):
        """Вычисляет хиты с учётом класса и модификатора от конституции"""
        constitution_mod = (self.abilities.get('constitution', 10) - 10) // 2
        return self.hero_class.hit_die + constitution_mod

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Герой"
        verbose_name_plural = "Герои"
