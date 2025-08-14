from rest_framework import serializers
from .models import Map, World, Terrain, Object, Tile
from config.s3_storage import generate_presigned_url


class TerrainSerializer(serializers.ModelSerializer):
    sprite = serializers.SerializerMethodField()

    class Meta:
        model = Terrain
        fields = ('id', 'name', 'sprite', 'is_rigit', 'slow_down_factor')

    def get_sprite(self, obj):
        if obj.sprite:
            return generate_presigned_url(obj.sprite.name)
        return None


class ObjectSerializer(serializers.ModelSerializer):
    sprite = serializers.SerializerMethodField()

    class Meta:
        model = Object
        fields = ('id', 'name', 'sprite', 'is_passable', 'block_vision')

    def get_sprite(self, obj):
        if obj.sprite:
            return generate_presigned_url(obj.sprite.name)
        return None


class TileReadSerializer(serializers.ModelSerializer):
    terrain = TerrainSerializer()
    object = ObjectSerializer(allow_null=True, required=False)

    class Meta:
        model = Tile
        fields = ('x', 'y', 'terrain', 'object',)


class TileWriteSerializer(serializers.ModelSerializer):
    terrain = serializers.PrimaryKeyRelatedField(queryset=Terrain.objects.all())
    object = serializers.PrimaryKeyRelatedField(
        queryset=Object.objects.all(), required=False, allow_null=True
    )

    class Meta:
        model = Tile
        fields = ('x', 'y', 'terrain', 'object')


class MapReadSerializer(serializers.ModelSerializer):
    tile = TileReadSerializer(many=True, source='tiles')

    class Meta:
        model = Map
        fields = ('name', 'width', 'height', 'created_at', 'tile')
        read_only_fields = ('created_at',)


class MapWriteSerializer(serializers.ModelSerializer):
    tile = TileWriteSerializer(many=True, source='tiles')

    class Meta:
        model = Map
        fields = ('name', 'width', 'height', 'created_at', 'tile')
        read_only_fields = ('created_at',)

    def create(self, validated_data):
        tiles_data = validated_data.pop('tiles')
        map_instance = Map.objects.create(**validated_data)

        for tile_data in tiles_data:
            terrain = tile_data.pop('terrain')
            obj = tile_data.pop('object', None)

            Tile.objects.create(
                map=map_instance,
                terrain=terrain,
                object=obj,
                **tile_data
            )

        return map_instance


class WorldSerializer(serializers.ModelSerializer):
    maps = MapReadSerializer(many=True, required=False)

    class Meta:
        model = World
        fields = ('id', 'name', 'description', 'created_at', 'maps')
        read_only_fields = ('created_at',)
