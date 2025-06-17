from django.contrib import admin

from monsters.models import Monster


@admin.register(Monster)
class MonsterAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "type", "size", "alignment", "cr", "ac", "hp_avg"
    )
    list_filter = ("type", "size", "alignment",)
    search_fields = ("name", "languages",)
    fieldsets = (
        (None, {
            'fields': (
            'name', 'type', 'size', 'alignment', 'image',)
        }),
        ('Боевая статистика', {
            'fields': (
            'cr', 'ac', 'hp_avg', 'hp_formula', 'speed', 'stats_json')
        }),
        ('Навыки и чувства', {
            'fields': ('skills', 'senses')
        }),
        ('Сопротивления и уязвимости', {
            'fields': ('immunities', 'resistances', 'vulnerabilities')
        }),
        ('Поведение и AI', {
            'fields': (
            'traits_json', 'actions_json', 'loot_rewards', 'ai_logic_json')
        }),
        ('Прочее', {
            'fields': ('languages',)
        })
    )
