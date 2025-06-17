from rest_framework import serializers
from .models import Map, TerrainTile, MapObject, World


class TerrainTileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TerrainTile
        fields = ('x', 'y', 'tile_type')


class MapObjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = MapObject
        fields = ('asset_id', 'x', 'y', 'width', 'height', 'is_obstacle')


class MapSerializer(serializers.ModelSerializer):
    terrain = serializers.ListField(
        child=serializers.ListField(
            child=serializers.CharField()
        ), write_only=True
    )
    map_objects = MapObjectSerializer(many=True)

    class Meta:
        model = Map
        fields = (
            'id',
            'name',
            'width',
            'height',
            'terrain',
            'map_objects',
            'created_at')
        read_only_fields = ('created_at',)

    def create(self, validated_data):
        terrain_data = validated_data.pop('terrain')
        objects_data = validated_data.pop('objects')
        map_instance = Map.objects.create(**validated_data)

        # Преобразуем двумерный массив в объекты TerrainTile
        terrain_tiles = []
        for y, row in enumerate(terrain_data, start=1):
            for x, tile_type in enumerate(row, start=1):
                print(y, x)
                if tile_type.strip():
                    terrain_tiles.append(TerrainTile(
                        map=map_instance, x=x, y=y, tile_type=tile_type
                    ))
        TerrainTile.objects.bulk_create(terrain_tiles)

        map_objects = [
            MapObject(map=map_instance, **obj) for obj in objects_data
        ]
        MapObject.objects.bulk_create(map_objects)

        return map_instance


class WorldSerializer(serializers.ModelSerializer):
    maps = MapSerializer(many=True, required=False)

    class Meta:
        model = World
        fields = ('id', 'name', 'description', 'created_at', 'maps')
        read_only_fields = ('created_at',)
