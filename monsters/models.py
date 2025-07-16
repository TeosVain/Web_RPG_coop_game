from django.db import models


class Monster(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название монстра")  # Название монстра
    type = models.CharField(verbose_name="Тип монстра", help_text="beast, undead, humanoid")
    size = models.CharField(verbose_name="Размер монстра", null=True, blank=True, help_text="small, medium, large")
    image = models.ImageField(verbose_name="Изображение монстра", null=True, blank=True)
    languages = models.CharField(verbose_name="Язык", help_text="common, goblin и т.д.", null=True, blank=True)

    # Характеристики монстра
    level = models.IntegerField(default=1, verbose_name="Уровень монстра")  # Уровень монстра
    strength = models.IntegerField(default=0, verbose_name="Сила")  # Сила монстра
    dexterity = models.IntegerField(default=0, verbose_name="Ловкость")  # Ловкость монстра
    intelligence = models.IntegerField(default=0, verbose_name="Интеллект")  # Интеллект монстра
    wisdom = models.IntegerField(default=0, verbose_name="Мудрость")  # Мудрость монстра
    charisma = models.IntegerField(default=0, verbose_name="Харизма")  # Харизма монстра
    hit_points = models.IntegerField(default=0, verbose_name="Очки жизни")  # Очки жизни монстра
    speed = models.IntegerField(default=30, verbose_name="Скорость")  # Скорость монстра в футах

    # Позиция героя на карте
    x = models.IntegerField(default=0, verbose_name="Координата X")  # Координата X на карте
    y = models.IntegerField(default=0, verbose_name="Координата Y")  # Координата Y на карте

    class Meta:
        verbose_name = "Монстр"
        verbose_name_plural = "Монстры"

    def __str__(self):
        return f"{self.name}"
