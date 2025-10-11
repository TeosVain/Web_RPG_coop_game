from django.contrib import admin

from scenario.models import Scenario, ScenarioMonster, Session, Lobby, LobbySlot


class LobbySlotInline(admin.TabularInline):
    model = LobbySlot
    extra = 1  # сколько пустых форм по умолчанию
    autocomplete_fields = ['player']  # если игроков много


class ScenarioMonsterInline(admin.TabularInline):
    model = ScenarioMonster
    extra = 1
    autocomplete_fields = ['monster']


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)
    inlines = [ScenarioMonsterInline]

@admin.register(Lobby)
class LobbyAdmin(admin.ModelAdmin):
    list_display = ('id', 'scenario', 'host', 'max_slots', 'is_open', 'players_count', 'created_at')
    list_filter = ('is_open', 'created_at')
    search_fields = ('scenario__name', 'host__username')
    ordering = ('-created_at',)
    inlines = [LobbySlotInline]

@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    pass