from django.db import models

from config.constants import NULLABLE


class Map(models.Model):
    name = models.CharField(max_length=100)
    width = models.PositiveIntegerField(default=1)
    height = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Terrain(models.Model):
    name = models.CharField(max_length=50)
    sprite = models.ImageField(upload_to='terrains/', null=True, blank=True)
    is_rigit = models.BooleanField(default=True,) # Поле-пример для определения жесткости поверхности
    slow_down_factor = models.FloatField(default=1.0) # Поле-пример фактор замедления передвижения по этой поверхности

    def __str__(self):
        return self.name


class Object(models.Model):
    name = models.CharField(max_length=50)
    sprite = models.ImageField(upload_to='objects/', null=True, blank=True)
    is_passable = models.BooleanField(default=False) # Поле-пример для определения проходимости объекта
    block_vision = models.BooleanField(default=True) # Поле-пример для определения блокировки видимости

    def __str__(self):
        return self.name


class Tile(models.Model):
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='tiles')
    x = models.IntegerField()
    y = models.IntegerField()
    terrain = models.ForeignKey(Terrain, on_delete=models.PROTECT)
    object = models.ForeignKey(
        Object, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        unique_together = ('map', 'x', 'y')


class World(models.Model):
    """Модель для представления мира, содержащего карты.
    Оставил от предыдущей версии, так как она может быть полезна для расширения функционала.
    Но пока не используется.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(**NULLABLE)
    created_at = models.DateTimeField(auto_now_add=True)
    maps = models.ForeignKey(
        Map,
        related_name='worlds',
        on_delete=models.CASCADE, default=1
    )

    def __str__(self):
        return self.name
