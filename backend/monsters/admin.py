from django.contrib import admin
from .models import Monster


@admin.register(Monster)
class MonsterAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "challenge_rating",
        "armor_class",
        "initiative",
        "speed",
        "hit_points",
        "attack",
    )
    list_filter = ("challenge_rating", "armor_class", "speed")
    search_fields = ("name",)
    ordering = ("challenge_rating", "name")
    readonly_fields = ("ability_modifiers",)

    fieldsets = (
        ("Общее", {
            "fields": ("name", "description") if "description" in [f.name for f in Monster._meta.fields] else ("name",)
        }),
        ("Характеристики", {
            "fields": ("abilities", "ability_modifiers")
        }),
        ("Боевые параметры", {
            "fields": ("armor_class", "initiative", "speed", "hit_points", "attack", "challenge_rating")
        }),
    )

    def ability_modifiers(self, obj):
        """Отображаем модификаторы в админке"""
        if not obj.abilities:
            return "-"
        return {
            key: (value - 10) // 2
            for key, value in obj.abilities.items()
        }
    ability_modifiers.short_description = "Модификаторы характеристик"