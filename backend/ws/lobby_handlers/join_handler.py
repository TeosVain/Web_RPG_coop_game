from channels.db import database_sync_to_async

from scenario.models import Lobby
from ws.utils import send_lobby_input_error
from ws.lobby_handlers.utils import assign_slot, get_free_slot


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
    result = {
        "slot_number": slot.slot_number,
        "player_username": user.username,
        "hero_name": slot.hero.name if slot.hero else None,
        "ready": slot.ready,
    } # нужно добавить информацию о всех слотах лобби !!!!
    return result
