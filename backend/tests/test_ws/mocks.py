from ws.lobby_handlers.lobby_handler import _cleanup_player


class MockConsumer:
    def __init__(self, user, lobby_id):
        self.scope = {
            "user": user,
            "url_route": {"kwargs": {"lobby_id": lobby_id}},
        }
        self.sent_messages = []
        self.lobby_id = lobby_id

    async def send_json(self, content):
        self.sent_messages.append(content)

    async def group_event(self, **kwargs):
        pass

    async def disconnect(self):
        await _cleanup_player(self)
