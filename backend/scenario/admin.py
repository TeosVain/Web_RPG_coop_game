from django.contrib import admin

from scenario.models import Scenario, ScenarioHero, ScenarioMonster, Session


class ScenarioHeroInline(admin.TabularInline):
    model = ScenarioHero
    extra = 1  # сколько пустых форм по умолчанию
    autocomplete_fields = ['hero']  # если героев много


class ScenarioMonsterInline(admin.TabularInline):
    model = ScenarioMonster
    extra = 1
    autocomplete_fields = ['monster']


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)
    inlines = [ScenarioHeroInline, ScenarioMonsterInline]


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    pass