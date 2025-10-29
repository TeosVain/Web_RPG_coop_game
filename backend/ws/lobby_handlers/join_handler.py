from channels.db import database_sync_to_async

from scenario.models import Lobby, LobbySlot
from ws.utils import send_lobby_input_error
from ws.lobby_handlers.utils import assign_slot, get_free_slot


def get_lobby_slots(lobby_id):
    return list(
        LobbySlot.objects
        .filter(lobby_id=lobby_id)
        .select_related('player', 'hero')
        .all()
    )

async def get_reserved_slot_data(lobby_id):
    """Получение данных о зарезервированных слотах в лобби"""
    slots = await database_sync_to_async(get_lobby_slots)(lobby_id)
    reserved_slots = []
    for slot in slots:
        player_username = slot.player.username if slot.player and hasattr(slot.player, 'username') else None
        hero_name = slot.hero.name if slot.hero and hasattr(slot.hero, 'name') else None
        reserved_slots.append({
            "slot_number": slot.slot_number,
            "player_username": player_username,
            "hero_name": hero_name,
            "ready": slot.ready,
        })
    return reserved_slots


async def handle_join_lobby(consumer):
    """ Обработчик подключения к лобби, реализованы стандартные проверки и назначение слота,
    ToDo: сделать проверку пользователей в лобби на разрешение входа (например, по паролю)
    """
    user = consumer.scope["user"]
    lobby_id = consumer.scope["url_route"]["kwargs"]["lobby_id"]
    if not user.is_authenticated:
        await send_lobby_input_error(consumer, "not_authenticated", "Пользователь не аутентифицирован")
        return None
    try:
        lobby = await database_sync_to_async(Lobby.objects.get)(id=lobby_id)
    except Lobby.DoesNotExist:
        await send_lobby_input_error(consumer, "lobby_not_found", "Лобби не найдено")
        return None
    if not lobby.is_open:
        await send_lobby_input_error(consumer, "lobby_closed", "Лобби закрыто")
        return None
    slot = await get_free_slot(lobby)
    if not slot:
        await send_lobby_input_error(consumer, "lobby_full", "В лобби нет свободных слотов")
        return None
    slot = await database_sync_to_async(assign_slot)(slot, user)
    reserved_slot_data = await get_reserved_slot_data(lobby_id)
    result = {
        "slot_number": slot.slot_number,
        "player_username": user.username,
        "hero_name": slot.hero.name if slot.hero else None,
        "ready": slot.ready,
        "all_reserved_slots": reserved_slot_data
    }
    return result


