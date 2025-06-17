from channels.generic.websocket import AsyncWebsocketConsumer
import json

from handbooks.ecs import Position, Health
from handbooks.views import WORLD


class BattleConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send(text_data=json.dumps({"status": "connected"}))

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data.get("action") == "tick":
            WORLD.update()
            result = []
            for entity in WORLD.entities:
                pos = entity.get_component(Position)
                hp = entity.get_component(Health)
                result.append({"id": entity.id, "x": pos.x, "y": pos.y, "hp": hp.current})
            await self.send(text_data=json.dumps({"entities": result}))

    async def disconnect(self, close_code):
        pass
