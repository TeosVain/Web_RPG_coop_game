from django.db import models

from hero.models import Hero
from maps.models import Map
from monsters.models import Monster
from users.models import User

from config.constants import SESSION_STATUSES


class HeroInstanceBase(models.Model):
    hero = models.ForeignKey(Hero, on_delete=models.CASCADE)
    position_x = models.IntegerField()
    position_y = models.IntegerField()

    class Meta:
        abstract = True


class MonsterInstanceBase(models.Model):
    monster = models.ForeignKey(Monster, on_delete=models.CASCADE)
    position_x = models.IntegerField()
    position_y = models.IntegerField()

    class Meta:
        abstract = True


class Scenario(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    map = models.ForeignKey(Map, on_delete=models.CASCADE)
    monsters = models.ManyToManyField(Monster, through="ScenarioMonster")
    heroes = models.ManyToManyField(Hero, through="ScenarioHero")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ScenarioHero(HeroInstanceBase):
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('scenario', 'hero')


class ScenarioMonster(MonsterInstanceBase):
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('scenario', 'monster')


class Session(models.Model):
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)
    player = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=SESSION_STATUSES)


class SessionHero(HeroInstanceBase):
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    session_creature_id = models.PositiveIntegerField()
    current_hp = models.IntegerField()
    is_alive = models.BooleanField(default=True)

    class Meta:
        unique_together = ('session', 'hero')


class SessionMonster(MonsterInstanceBase):
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    session_creature_id = models.PositiveIntegerField()
    current_hp = models.IntegerField()
    is_alive = models.BooleanField(default=True)

    class Meta:
        unique_together = ('session', 'monster')