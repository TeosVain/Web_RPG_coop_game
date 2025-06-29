from django.contrib import admin
from .models import Race, Class, Hero


# Регистрация модели Race
@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'strength_bonus', 'speed_bonus', 'dexterity_bonus', 'intelligence_bonus', 'wisdom_bonus',
        'charisma_bonus')
    search_fields = ('name',)
    list_filter = (
        'strength_bonus', 'speed_bonus', 'dexterity_bonus', 'intelligence_bonus', 'wisdom_bonus', 'charisma_bonus')


# Регистрация модели Class
@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'primary_stat', 'strength_bonus', 'speed_bonus', 'dexterity_bonus', 'intelligence_bonus',
        'wisdom_bonus',
        'charisma_bonus')
    search_fields = ('name',)
    list_filter = (
        'primary_stat', 'strength_bonus', 'speed_bonus', 'dexterity_bonus', 'intelligence_bonus', 'wisdom_bonus',
        'charisma_bonus')


# Регистрация модели Hero
@admin.register(Hero)
class HeroAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'user', 'race', 'hero_class', 'level', 'strength', 'dexterity', 'intelligence', 'wisdom', 'charisma',
        'hit_points', 'speed', 'x', 'y')
    search_fields = ('name', 'user__email', 'race__name', 'hero_class__name')
    list_filter = ('level', 'race', 'hero_class', 'user')
