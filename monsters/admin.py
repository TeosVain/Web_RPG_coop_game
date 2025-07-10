from django.contrib import admin

from monsters.models import Monster


@admin.register(Monster)
class MonsterAdmin(admin.ModelAdmin):
    # Отображение полей в админке
    list_display = (
        'name',
        'type',
        'size',
        'level',
        'hit_points',
        'strength',
        'dexterity',
        'intelligence',
        'wisdom',
        'charisma',
        'speed',
        'x',
        'y'
    )

    # Настройка фильтров в админке
    list_filter = ('name', 'type', 'size')

    # Возможность поиска по полям
    search_fields = ('name', 'type')

    # Сортировка по умолчанию
    ordering = ('name',)
