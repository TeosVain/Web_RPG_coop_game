from django.contrib import admin

from handbooks.models import Class, Spell, ClassFeature


# @admin.register(Monster)
# class MonsterAdmin(admin.ModelAdmin):
#     list_display = (
#         "id", "name", "type", "size", "alignment", "cr", "ac", "hp_avg"
#     )
#     list_filter = ("type", "size", "alignment",)
#     search_fields = ("name", "languages",)
#     fieldsets = (
#         (None, {
#             'fields': (
#             'name', 'type', 'size', 'alignment', 'image',)
#         }),
#         ('Боевая статистика', {
#             'fields': (
#             'cr', 'ac', 'hp_avg', 'hp_formula', 'speed', 'stats_json')
#         }),
#         ('Навыки и чувства', {
#             'fields': ('skills', 'senses')
#         }),
#         ('Сопротивления и уязвимости', {
#             'fields': ('immunities', 'resistances', 'vulnerabilities')
#         }),
#         ('Поведение и AI', {
#             'fields': (
#             'traits_json', 'actions_json', 'loot_rewards', 'ai_logic_json')
#         }),
#         ('Прочее', {
#             'fields': ('languages',)
#         })
#     )


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name"
    )
    search_fields = (
        "name",
    )


@admin.register(Spell)
class SpellAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'level', 'school', 'range', 'duration',
        'damage_type', 'requires_concentration'
    )
    list_filter = (
        'level', 'school', 'requires_concentration',
        'requires_attack_roll', 'requires_save', 'damage_type'
    )
    search_fields = ('name', 'school', 'components', 'effect_tag')
    ordering = ('level', 'name')
    fieldsets = (
        (None, {
            'fields': (
                'name', 'level', 'school'
            )
        }),
        ("Время и дистанция", {
            'fields': (
                'casting_time', 'range', 'duration', 'requires_concentration'
            )
        }),
        ("Компоненты и эффекты", {
            'fields': (
                'components',
                'targeting',
                'area_of_effect',
                'effect_tag',
                'details_json'
            )
        }),
        ("Боевые свойства", {
            'fields': (
                'requires_attack_roll',
                'requires_save',
                'damage_type',
                'damage_dice',
            )
        })
    )


@admin.register(ClassFeature)
class ClassFeatureAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "level")
