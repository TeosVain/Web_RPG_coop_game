from django.db import models
from utils import NULLABLE
from maps.models import World


class Monster(models.Model):
    name = models.CharField(verbose_name="Название монстра")
    type = models.CharField(
        verbose_name="Тип монстра",
        help_text="beast, undead, humanoid"
    )
    size = models.CharField(
        verbose_name="Размер монстра",
        help_text="small, medium, large",
        **NULLABLE
    )
    alignment = models.CharField(
        verbose_name="Характер",
        help_text="Neutral Evil, Chaotic Good",
        **NULLABLE
    )
    image = models.ImageField(
        verbose_name="Изображение монстра",
        **NULLABLE,
    )
    languages = models.CharField(
        verbose_name="Язык",
        help_text="common, goblin и т.д.",
        **NULLABLE
    )
    cr = models.FloatField(
        verbose_name="Challenge rating(рейтинг опасности)",
        help_text="Равен среднему уровню партии из четырёх приключенцев,"
                  "для которых данный противник представляет столкновение "
                  "средней сложности",
        **NULLABLE
    )
    hp_avg = models.IntegerField(verbose_name="Среднее HP", **NULLABLE)
    hp_formula = models.CharField(
        verbose_name="HP формула",
        help_text="Формула расчета HP, например '5d8+5'",
        **NULLABLE
    )
    ac = models.IntegerField(verbose_name="Класс брони", **NULLABLE)
    speed = models.JSONField(
        verbose_name="Скорость передвижения",
        default=dict,
        **NULLABLE
    )
    stats_json = models.JSONField(
        verbose_name="Статы",
        default=dict,
        help_text="strength, dexterity, constitution, intelligence, wisdom, "
                  "charisma",
        **NULLABLE
    )
    skills = models.JSONField(
        verbose_name="Навыки",
        default=dict,
        help_text="perception, stealth и т.д.",
        **NULLABLE
    )
    senses = models.JSONField(
        verbose_name="Чувства",
        default=dict,
        **NULLABLE
    )
    immunities = models.JSONField(
        verbose_name="Иммунитет",
        default=list,
        help_text="poison, fire и т.д.",
        **NULLABLE
    )
    resistances = models.JSONField(
        verbose_name="Сопротивления",
        default=list,
        help_text="poison, fire и т.д.",
        **NULLABLE
    )
    vulnerabilities = models.JSONField(
        verbose_name="Уязвимости",
        default=list,
        help_text="poison, fire и т.д.",
        **NULLABLE
    )
    traits_json = models.JSONField(
        verbose_name="Пассивные фичи",
        default=list,
        help_text="лучше хранить как массив объектов (list[dict])",
        **NULLABLE
    )
    actions_json = models.JSONField(
        verbose_name="Список действий",
        default=list,
        help_text="bite, claw, multiattack",
        **NULLABLE
    )
    loot_rewards = models.JSONField(
        verbose_name="loot, золото",
        default=dict,
        help_text="Словарь с лутом: {'gold': 10, 'items': [...]}",
        **NULLABLE
    )
    legendary_actions = models.JSONField(
        verbose_name="легендарные действия",
        default=list,
        help_text="для боссов - список",
        **NULLABLE
    )
    ai_logic_json = models.JSONField(
        verbose_name="Логика поведения ИИ",
        default=dict,
        help_text="Будет использоваться для настройки декораторов ИИ-поведения,"
                  "поскольку, например, гоблины более трусливые и будут "
                  "вести себя в бою соответственно",
        **NULLABLE
    )

    class Meta:
        # app_label = "app_game"
        db_table = "monsters"
        verbose_name = "Монстр"
        verbose_name_plural = "Монстры"

    def __str__(self):
        return f"{self.name}"


class MonsterPlacement(models.Model):
    monster = models.ForeignKey(Monster, on_delete=models.CASCADE, related_name='placements')
    world = models.ForeignKey(World, on_delete=models.CASCADE, related_name='monsters')
    x = models.PositiveIntegerField()
    y = models.PositiveIntegerField()
    current_hp = models.IntegerField(null=True, blank=True)
    is_alive = models.BooleanField(default=True)
    spawned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('world', 'x', 'y')  # Один монстр на клетку

    def __str__(self):
        return f"{self.monster.name} in {self.world.name} @ ({self.x}, {self.y})"
