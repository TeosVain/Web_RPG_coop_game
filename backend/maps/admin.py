from django.contrib import admin

from maps.models import World, Map, Object, Terrain, Tile


class TileInline(admin.TabularInline):
    model = Tile
    extra = 10

@admin.register(World)
class WorldAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)


@admin.register(Map)
class MapAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'width', 'height', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)
    inlines = [TileInline]


@admin.register(Object)
class ObjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_passable', 'block_vision')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Terrain)
class TerrainAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_rigit', 'slow_down_factor')
    search_fields = ('name',)
    ordering = ('name',)

