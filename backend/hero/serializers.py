from rest_framework import serializers
from .models import Race, CharacterClass, Hero


class RaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Race
        fields = [
            'id', 'name', 'description', 'ability_bonuses',
            'speed', 'size',
        ]


class CharacterClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = CharacterClass
        fields = [
            'id', 'name', 'description',
            'hit_die', 'spellcasting'
        ]

#ссылка на картинку не защищена
class HeroSerializer(serializers.ModelSerializer):
    race = RaceSerializer(read_only=True)
    race_id = serializers.PrimaryKeyRelatedField(
        queryset=Race.objects.all(), source='race', write_only=True
    )

    hero_class = CharacterClassSerializer(read_only=True)
    hero_class_id = serializers.PrimaryKeyRelatedField(
        queryset=CharacterClass.objects.all(), source='hero_class', write_only=True
    )

    abilities = serializers.SerializerMethodField()
    hit_points = serializers.SerializerMethodField()
    speed = serializers.SerializerMethodField()

    class Meta:
        model = Hero
        fields = [
            'id', 'user', 'name', 'level',
            'race', 'race_id',
            'hero_class', 'hero_class_id',
            'base_abilities',
            'abilities', 'hit_points', 'speed', 'sprite'
        ]
        read_only_fields = ['user', 'abilities', 'hit_points', 'speed']

    def get_abilities(self, obj):
        return obj.abilities

    def get_hit_points(self, obj):
        return obj.hit_points

    def get_speed(self, obj):
        return obj.speed

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)