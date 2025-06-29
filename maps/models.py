from django.db import models

from utils import NULLABLE


class Map(models.Model):
    name = models.CharField(max_length=100)
    width = models.PositiveIntegerField(default=1)
    height = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class World(models.Model):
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


class TerrainTile(models.Model):
    TILE_CHOICES = [
        ('grass', 'Grass'),
        ('path', 'Path'),
        ('water', 'Water'),
        ('dirt', 'Dirt'),
        ('stone_floor', 'Stone Floor'),
        ('stream', 'Stream'),
        # добавь при необходимости
    ]

    map = models.ForeignKey(Map, related_name='terrain', on_delete=models.CASCADE)
    x = models.PositiveIntegerField()
    y = models.PositiveIntegerField()
    tile_type = models.CharField(max_length=50)

    class Meta:
        unique_together = ('map', 'x', 'y')


class MapObject(models.Model):
    map = models.ForeignKey(
        Map, related_name='map_objects', on_delete=models.CASCADE
    )
    asset_id = models.CharField(max_length=100)  # Например, 'tree_fir', 'house_small'
    x = models.PositiveIntegerField()
    y = models.PositiveIntegerField()
    width = models.PositiveIntegerField(default=1)
    height = models.PositiveIntegerField(default=1)
    is_obstacle = models.BooleanField(default=False)
