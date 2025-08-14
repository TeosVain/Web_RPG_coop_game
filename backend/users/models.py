from django.contrib.auth.models import AbstractUser
from django.db import models
from rest_framework.exceptions import ValidationError

from monsters.models import Monster

class User(AbstractUser):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=254, verbose_name="Почта", unique=True)
    light_theme = models.BooleanField(default=False, verbose_name="Светлая тема")
    dark_theme = models.BooleanField(default=True, verbose_name="Темная тема")
    avatar = models.ImageField(verbose_name="Аватар", blank=True, null=True)
    # is_subscribed = models.BooleanField(default=False, verbose_name="Подписка")

    def clean(self):
        if self.light_theme and self.dark_theme:
            raise ValidationError("Нельзя включать одновременно светлую и тёмную темы")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username


class Feedback(models.Model): # Не используется
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class FavoriteMonster(models.Model):  # Не используется
    user_id = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="ссылка на пользователя"
    )
    monster_id = models.ForeignKey(
        Monster,
        on_delete=models.CASCADE,
        verbose_name="ссылка на монстра"
    )

    class Meta:
        db_table = "favorite_monsters"
        verbose_name = "Избранный монстр"
        verbose_name_plural = "Избранные монстры"
        unique_together = ("user_id", "monster_id")

    def __str__(self):
        return f"{self.user_id.email} - {self.monster_id.name}"



