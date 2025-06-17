from django.contrib import admin
from .models import CharacterClass, ClassFeature, Race


class ClassFeatureInline(admin.TabularInline):
    model = ClassFeature
    extra = 1  # Сколько новых строк показывать по умолчанию
    fields = ("level", "name", "description")
    ordering = ("level",)


@admin.register(CharacterClass)
class CharacterClassAdmin(admin.ModelAdmin):
    list_display = ("name", "hit_die", "primary_stat")
    list_filter = ("primary_stat",)
    search_fields = ("name",)
    inlines = [ClassFeatureInline]


@admin.register(ClassFeature)
class ClassFeatureAdmin(admin.ModelAdmin):
    list_display = ("name", "class_id", "level")
    list_filter = ("level", "class_id")
    search_fields = ("name", "description")


@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    list_display = ("name", "speed")
    search_fields = ("name",)
