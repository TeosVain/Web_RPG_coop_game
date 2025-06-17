from django.contrib.auth import get_user_model
from django.db import models

from utils import NULLABLE

User = get_user_model()


class CharacterClass(models.Model):
    stats = [
        ("STR", "Strength"),
        ("DEX", "Dexterity"),
        ("CON", "Constitution"),
        ("INT", "Intelligence"),
        ("WIS", "Wisdom"),
        ("CHA", "Charisma"),
    ]

    name = models.CharField(
        verbose_name="Название",
        help_text="fighter, cleric"
    )
    hit_die = models.CharField(
        verbose_name="Хит-значение кубика",
        help_text="При повышении уровня персонаж бросает этот кубик "
                  "(или берёт фиксированное значение), чтобы увеличить свои HP",
        **NULLABLE
    )
    primary_stat = models.CharField(
        max_length=3,
        choices=stats,
        verbose_name="Основная характеристика класса",
        help_text="от нее зависят его ключевые умения, броски и эффективность."
    )

    class Meta:
        verbose_name = "класс"
        verbose_name_plural = "классы"

    def __str__(self):
        return self.name


class ClassFeature(models.Model):
    class_id = models.ForeignKey(
        CharacterClass, on_delete=models.CASCADE, related_name='features'
    )
    level = models.IntegerField()
    name = models.CharField(max_length=100)
    description = models.TextField()

    class Meta:
        unique_together = ('class_id', 'level', 'name')
        verbose_name = "особенность класса"
        verbose_name_plural = "особенности класса"

    def __str__(self):
        return f"{self.name} (lvl {self.level})"


class Race(models.Model):
    name = models.CharField(max_length=50, unique=True)
    speed = models.IntegerField(default=30)
    traits = models.JSONField(
        default=dict,
        help_text='Пример: {"darkvision": True, "resistances": ["poison"]}'
    )

    class Meta:
        verbose_name = "раса"
        verbose_name_plural = "расы"

    def __str__(self):
        return self.name


# class Character(models.Model):
#     user = models.ForeignKey(
#         User, on_delete=models.CASCADE, related_name="characters"
#     )  # 🔗 Владелец персонажа
#
#     name = models.CharField(max_length=100)
#     level = models.IntegerField(default=1)
#
#     character_class = models.ForeignKey(CharacterClass, on_delete=models.PROTECT)
#     race = models.ForeignKey(Race, on_delete=models.PROTECT)
#
#     stats = models.JSONField()  # Пример: {"STR": 16, "DEX": 14, ...}
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     def __str__(self):
#         return f"{self.name} (lvl {self.level})"


