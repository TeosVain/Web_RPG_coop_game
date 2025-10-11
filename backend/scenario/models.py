from django.conf import settings
from django.db import models

from hero.models import Hero
from maps.models import Map
from monsters.models import Monster

from config.constants import SESSION_STATUSES

# ---------------- Abstract Base Classes ----------------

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

# ---------------- Scenario Models ----------------

class Scenario(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    map = models.ForeignKey(Map, on_delete=models.CASCADE)
    monsters = models.ManyToManyField(Monster, through="ScenarioMonster") # maybe will be changed in future
    danger_level = models.IntegerField(default=4) # ToDo: Make auto-calculated field from monsters
    recomended_quntity_of_players = models.IntegerField(default=4) # ToDo: Make auto-calculated field from danger_level
    default_starting_positions = models.JSONField(null=True, blank=True) # Maybe devide to monsters and heroes, now it's only for heroes
    is_public = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ScenarioMonster(MonsterInstanceBase):
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('scenario', 'monster')

# ---------------- Lobby Models ----------------

class Lobby(models.Model):
    scenario = models.ForeignKey(
        Scenario,
        on_delete=models.CASCADE
    )
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='hosted_lobbies'
    )
    max_slots = models.PositiveSmallIntegerField()
    is_open = models.BooleanField(default=True)
    # status = models.CharField(
    #     max_length=20,
    #     choices=[
    #         ("waiting", "Waiting"),
    #         ("active", "Active"),
    #         ("finished", "Finished")
    #     ],
    #     default="waiting"
    # )
    # started_at = models.DateTimeField(null=True, blank=True)
    # finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lobby {self.id})"

    @property
    def players_count(self):
        return self.slots.filter(player__isnull=False).count()
    
    @property
    def all_ready(self):
        """
        Проверяет, что все слоты с игроками готовы.
        Пустые слоты игнорируются.
        """
        slots_with_players = self.slots.filter(player__isnull=False)
        return all(slot.ready for slot in slots_with_players)


class LobbySlot(models.Model):
    lobby = models.ForeignKey(
        Lobby,
        on_delete=models.CASCADE,
        related_name='slots'
    )
    player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lobby_slots'
    )
    hero = models.ForeignKey(
        Hero,  # пользовательский герой
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    ready = models.BooleanField(default=False)
    slot_number = models.PositiveSmallIntegerField()  # порядковый номер слота, удобно для UI

    class Meta:
        unique_together = ('lobby', 'slot_number')
        ordering = ['slot_number']

    def __str__(self):
        player_name = self.player.username if self.player else "Empty"
        return f"Lobby {self.lobby.id} Slot {self.slot_number}: {player_name}"

# ---------------- Session Models ----------------

class Session(models.Model):
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)
    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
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