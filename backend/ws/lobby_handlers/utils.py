import random
from django.db import transaction
from channels.db import database_sync_to_async

from hero.models import Hero
from scenario.models import Session, ScenarioMonster, SessionHero, SessionMonster
from game_engine.init_structures import init_structures


def assign_slot(slot, user):
    slot.player = user
    slot.save()
    return slot


async def get_free_slot(lobby):
    def _get_slot():
        with transaction.atomic():
            return lobby.slots.select_for_update().filter(player__isnull=True).first()
    return await database_sync_to_async(_get_slot)()


async def close_lobby(consumer, lobby):
    group_name = f"lobby_{lobby.id}"
    await consumer.channel_layer.group_send(
        group_name,
        {
            "type": "lobby_closed_event",
            "lobby_id": lobby.id,
            "reason": "host_left"
        }
    )
    await database_sync_to_async(lobby.delete)()


def get_position_for_hero(positions):
    position = random.choice(positions)
    positions.remove(position)
    return position


def create_session_from_lobby(lobby):
    positions = lobby.scenario.default_starting_positions
    with transaction.atomic():
        session = Session.objects.create(
            scenario=lobby.scenario,
            player=lobby.host,
            status='running'
        )
        session_creature_id_counter = 1
        heroes = []
        for hero in Hero.objects.filter(lobbyslot__lobby=lobby):
            random_position_x, random_position_y = get_position_for_hero(positions)
            heroes.append(SessionHero(
                session=session,
                hero=hero,
                position_x=random_position_x,
                position_y=random_position_y,
                current_hp=hero.hit_points,
                is_alive=True,
                session_creature_id=session_creature_id_counter,
                player=hero.user
            ))
            session_creature_id_counter += 1
        SessionHero.objects.bulk_create(heroes)
        monsters = []
        for monster in ScenarioMonster.objects.filter(scenario=lobby.scenario):
            monsters.append(SessionMonster(
                session=session,
                monster=monster.monster,
                position_x=monster.position_x,
                position_y=monster.position_y,
                current_hp=monster.monster.hit_points,
                is_alive=True,
                session_creature_id=session_creature_id_counter
            ))
            session_creature_id_counter += 1
        SessionMonster.objects.bulk_create(monsters)
        init_structures(session)
    return session