from django.db import models

from utils import NULLABLE


class Class(models.Model):
    name = models.CharField(
        verbose_name="Название класса",
        help_text="fighter, cleric"
    )
    hit_die = models.CharField(
        verbose_name="кубик здоровья",
        help_text="Сколько здоровья (HP) получает персонаж или монстр "
                  "при повышении уровня или при восстановлении HP на отдыхе."
    )
    primary_stat = models.CharField(
        max_length=20,
        verbose_name="Основная характеристика",
        help_text="Используется для заклинаний или атак: "
                  "strength, dexterity и т.д."
    )

    class Meta:
        db_table = "classes"
        verbose_name = "Класс"
        verbose_name_plural = "Классы"

    def __str__(self):
        return self.name


class Spell(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Название заклинания",
        unique=True
    )
    level = models.PositiveSmallIntegerField(
        verbose_name="Уровень заклинания",
        help_text="0 — cantrip, 1-9 — уровни"
    )
    school = models.CharField(
        max_length=50,
        verbose_name="Школа магии",
        help_text="Evocation, Necromancy, Abjuration и т.д."
    )
    casting_time = models.CharField(
        max_length=100,
        verbose_name="Время накладывания",
        help_text="Сколько времени тратится (обычно «1 action»)"
    )
    range = models.CharField(
        max_length=100,
        verbose_name="Дальность",
        help_text="«60 ft», «Touch», «Self», «30 ft radius» и т.д."
    )
    duration = models.CharField(
        max_length=100,
        verbose_name="Длительность",
        help_text="«Instantaneous», «Concentration, up to 1 minute»"
    )
    components = models.CharField(
        max_length=255,
        verbose_name="Компоненты",
        help_text="V, S, M (a bit of fleece)"
    )
    requires_concentration = models.BooleanField(
        default=False,
        verbose_name="Требует концентрации",
        help_text="Нужно ли поддерживать концентрацию"
    )
    requires_attack_roll = models.BooleanField(
        default=False,
        verbose_name="Бросок атаки",
        help_text="Нужно ли поддерживать концентрацию"
    )
    requires_save = models.CharField(
        max_length=10,
        choices=[('STR', 'STR'), ('DEX', 'DEX'), ('CON', 'CON'),
                 ('INT', 'INT'), ('WIS', 'WIS'), ('CHA', 'CHA')],
        **NULLABLE,
        verbose_name="Спасбросок"
    )

    damage_type = models.CharField(
        max_length=50,
        **NULLABLE,
        verbose_name="Тип урона",
        help_text="fire, radiant, necrotic и т.д."
    )
    damage_dice = models.CharField(
        max_length=20,
        **NULLABLE,
        verbose_name="Кости урона",
        help_text="например, 2d6"
    )
    effect_tag = models.CharField(
        max_length=100,
        verbose_name="Краткий эффект",
        help_text="краткое описание эффекта(например, damage, heal, buff)"
    )
    area_of_effect = models.CharField(
        max_length=100,
        **NULLABLE,
        verbose_name="Область действия",
        help_text="'15 ft cone', '20 ft sphere', null"
    )
    targeting = models.CharField(
        max_length=100,
        verbose_name="Цель",
        help_text="one target, multiple, self, AOE"
    )
    details_json = models.JSONField(
        default=dict,
        verbose_name="Подробности (SRD RAW)",
        help_text="Полное описание заклинания"
    )

    class Meta:
        db_table = "spells"
        verbose_name = "Заклинание"
        verbose_name_plural = "Заклинания"

    def __str__(self):
        return f"{self.name} (Lvl {self.level})"


class ClassFeature(models.Model):
    class_id = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='class_features',
        verbose_name="Класс"
    )
    level = models.PositiveSmallIntegerField(
        verbose_name="Уровень",
        help_text="Уровень, на котором становится доступна особенность"
    )
    name = models.CharField(
        max_length=100,
        verbose_name="Название особенности"
    )
    description = models.TextField(
        verbose_name="Описание",
        help_text="Полное описание механики, влияния на бой, навыки и т.д."
    )

    class Meta:
        db_table = "class_features"
        verbose_name = "Особенность класса"
        verbose_name_plural = "Особенности классов"
        unique_together = ("class_id", "level", "name")
        ordering = ("class_id", "level")

    def __str__(self):
        return f"{self.class_id.name} - {self.name} (lvl {self.level})"
