from channels.db import database_sync_to_async

from scenario.models import LobbySlot, Lobby
from ws.utils import send_lobby_input_error, send_lobby_action_result
from ws.lobby_handlers.utils import close_lobby
from ws.lobby_handlers.utils import create_session_from_lobby


async def leave_lobby(consumer, data):
    await _cleanup_player(consumer)
    await consumer.close()


async def start_game(consumer, data):
    lobby_id = consumer.lobby_id
    user = consumer.scope["user"]
    lobby = await database_sync_to_async(lambda: Lobby.objects.select_related("host").get(id=lobby_id))()
    if lobby.host != user:
        await send_lobby_input_error(consumer, "not_host", "Только хост может начать игру")
        return
    is_ready = await database_sync_to_async(
        lambda: Lobby.objects.get(id=lobby_id).all_ready
    )()
    if not is_ready:
        await send_lobby_input_error(consumer, "not_all_ready", "Не все игроки готовы")
        return
    lobby.is_open = False
    session = await database_sync_to_async(create_session_from_lobby)(lobby)
    await database_sync_to_async(lobby.save)()
    await send_lobby_action_result(
        consumer,
        "start_game",
        {"session_id": session.id}
    )


async def _cleanup_player(consumer):
    lobby_id = consumer.lobby_id
    user = consumer.scope["user"]
    if user.is_anonymous:
        return
    try:
        slot = await database_sync_to_async(LobbySlot.objects.get)(lobby=lobby_id, player=user)
    except LobbySlot.DoesNotExist:
        return
    lobby = await database_sync_to_async(Lobby.objects.select_related("host").get)(id=lobby_id)
    if lobby.host.id == user.id:
        await close_lobby(consumer, lobby)
        return
    slot.player = None
    slot.hero = None
    slot.ready = False
    await database_sync_to_async(slot.save)()
    await send_lobby_action_result(consumer, "leave_lobby", {"slot_number": slot.slot_number})


