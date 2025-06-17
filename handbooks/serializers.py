from rest_framework import serializers

from handbooks.models import Class, Spell


# class MonsterSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Monster
#         fields = "__all__"


class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = "__all__"


class SpellSerializer(serializers.ModelSerializer):
    class Meta:
        model = Spell
        fields = "__all__"


class PositionSerializer(serializers.Serializer):
    x = serializers.IntegerField()
    y = serializers.IntegerField()


class EntitySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    position = PositionSerializer()


class MoveEntitySerializer(serializers.Serializer):
    entity_id = serializers.IntegerField()
    vx = serializers.FloatField()
    vy = serializers.FloatField()
