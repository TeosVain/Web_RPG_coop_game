from django.contrib.auth.models import AbstractUser
from django.db import models
from rest_framework.exceptions import ValidationError

from monsters.models import Monster
from utils import NULLABLE


class User(AbstractUser):

    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    email = models.EmailField(verbose_name="почта", unique=True)
    nickname = models.CharField(verbose_name="ник", unique=True, max_length=20)
    light_theme = models.BooleanField(
        verbose_name="Светлая тема",
        default=False
    )
    dark_theme = models.BooleanField(
        verbose_name="Темная тема",
        default=True
    )
    avatar = models.ImageField(verbose_name="аватар", **NULLABLE)
    is_subscribed = models.BooleanField(verbose_name="подписка", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
        # app_label = "app_default"

    def __str__(self):
        return self.email

    def clean(self):
        if self.light_theme and self.dark_theme:
            raise ValidationError(
                "You cannot enable both light and dark themes at the same time."
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Feedback(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class FavoriteMonster(models.Model):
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



