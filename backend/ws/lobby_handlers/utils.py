from django.db import transaction
from channels.db import database_sync_to_async


def assign_slot(slot, user):
    slot.player = user
    slot.save()
    return slot


async def get_free_slot(lobby):
    def _get_slot():
        with transaction.atomic():
            return lobby.slots.select_for_update().filter(player__isnull=True).first()
    return await database_sync_to_async(_get_slot)()


async def close_lobby(consumer):
    lobby = consumer.lobby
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