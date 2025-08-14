from django.contrib import admin
from .models import Race, CharacterClass, Hero
from .forms import RaceAdminForm


@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    form = RaceAdminForm

    list_display = ('name', 'speed', 'size')
    search_fields = ('name',)
    list_filter = ('size',)
    readonly_fields = ('id',)
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'size', 'speed')
        }),
        ('Бонусы к характеристикам', {
            'fields': ('ability_bonuses',),
        }),
    )

@admin.register(CharacterClass)
class CharacterClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'hit_die', 'spellcasting')
    search_fields = ('name',)
    list_filter = ('spellcasting',)
    readonly_fields = ('id',)
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'hit_die', 'spellcasting')
        }),
    )


@admin.register(Hero)
class HeroAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'hero_class', 'race', 'level', 'display_hit_points')
    search_fields = ('name', 'user__username')
    list_filter = ('level', 'hero_class', 'race')
    readonly_fields = ('abilities_display', 'hit_points_display', 'speed_display')

    fieldsets = (
        ('Общее', {
            'fields': ('user', 'name', 'level', 'race', 'hero_class')
        }),
        ('Характеристики', {
            'fields': ('base_abilities', 'abilities_display')
        }),
        ('Автоматические значения', {
            'fields': ('hit_points_display', 'speed_display')
        }),
    )

    def abilities_display(self, obj):
        return obj.abilities
    abilities_display.short_description = "Итоговые характеристики"

    def hit_points_display(self, obj):
        return obj.hit_points
    hit_points_display.short_description = "Хиты"

    def speed_display(self, obj):
        return obj.speed
    speed_display.short_description = "Скорость"

    def display_hit_points(self, obj):
        return obj.hit_points
    display_hit_points.short_description = "Хиты"