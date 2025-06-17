from django.contrib import admin

from users.models import User, FavoriteMonster


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "email", "nickname", "first_name", "last_name")
    search_fields = ("email", "nickname", "first_name", "last_name")


@admin.register(FavoriteMonster)
class FavoriteMonsterAdmin(admin.ModelAdmin):
    list_display = ("id", "user_id", "monster_id")