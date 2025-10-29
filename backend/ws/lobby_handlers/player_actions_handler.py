from channels.db import database_sync_to_async

from hero.models import Hero
from scenario.models import LobbySlot
from ws.utils import send_lobby_input_error, send_lobby_action_result, send_personal_lobby_action_result


async def get_list_heroes(consumer, data):
    user = consumer.scope["user"]
    heroes = await database_sync_to_async(list)(Hero.objects.filter(user=user).values("id", "name", "hero_class__name"))
    await send_personal_lobby_action_result(consumer, "get_list_heroes", {"heroes": heroes})


async def set_hero(consumer, data):
    lobby_id = consumer.lobby_id
    hero_id = data.get("hero_id")
    if not hero_id:
        await send_lobby_input_error(consumer, "missing_hero_id", "Поле 'hero_id' обязательно")
        return
    user = consumer.scope["user"]
    try:
        hero = await database_sync_to_async(Hero.objects.get)(id=hero_id, user=user)
    except Hero.DoesNotExist:
        await send_lobby_input_error(consumer, "hero_not_found", "Персонаж не найден")
        return
    try:
        slot = await database_sync_to_async(LobbySlot.objects.get)(lobby=lobby_id, player=user)
    except LobbySlot.DoesNotExist:
        await send_lobby_input_error(consumer, "not_in_lobby", "Пользователь не в лобби")
        return
    slot.hero = hero
    await database_sync_to_async(slot.save)()
    await send_lobby_action_result(consumer, "set_hero", {"hero_id": hero.id, "hero_name": hero.name, "slot_number": slot.slot_number})


async def set_ready(consumer, data):
    lobby_id = consumer.lobby_id
    user = consumer.scope["user"]
    try:
        slot = await database_sync_to_async(LobbySlot.objects.get)(lobby=lobby_id, player=user)
    except LobbySlot.DoesNotExist:
        await send_lobby_input_error(consumer, "not_in_lobby", "Пользователь не в лобби")
        return
    @database_sync_to_async
    def has_hero(slot):
        return slot.hero is not None
    if not await has_hero(slot):
        await send_lobby_input_error(consumer, "no_hero_selected", "Не выбран персонаж")
        return
    slot.ready = True
    await database_sync_to_async(slot.save)()

    await send_lobby_action_result(consumer, "set_ready", {"slot_number": slot.slot_number})


async def set_not_ready(consumer, data):
    lobby_id = consumer.lobby_id
    user = consumer.scope["user"]
    try:
        slot = await database_sync_to_async(LobbySlot.objects.get)(lobby=lobby_id, player=user)
    except LobbySlot.DoesNotExist:
        await send_lobby_input_error(consumer, "not_in_lobby", "Пользователь не в лобби")
        return
    slot.ready = False
    await database_sync_to_async(slot.save)()
    await send_lobby_action_result(consumer, "set_not_ready", {"slot_number": slot.slot_number})