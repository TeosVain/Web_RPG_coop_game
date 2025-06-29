from rest_framework import serializers
from .models import Race, Class, Hero


# Сериализатор для модели Race
class RaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Race
        fields = '__all__'


# Сериализатор для модели Class
class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = '__all__'


# Сериализатор для модели Hero
class HeroSerializer(serializers.ModelSerializer):
    race = serializers.PrimaryKeyRelatedField(queryset=Race.objects.all())  # Используем только ID расы
    hero_class = serializers.PrimaryKeyRelatedField(queryset=Class.objects.all())  # Используем только ID класса

    class Meta:
        model = Hero
        fields = '__all__'

    def create(self, validated_data):
        # Извлекаем ID расы и ID класса
        race = validated_data.pop('race')  # ID расы
        hero_class = validated_data.pop('hero_class')  # ID класса

        # Создаем героя с использованием полученных данных
        hero = Hero.objects.create(race=race, hero_class=hero_class, **validated_data)

        # Применяем бонусы и рассчитываем hit_points
        hero.apply_bonuses()

        return hero
