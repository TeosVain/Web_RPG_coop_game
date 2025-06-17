import json
from channels.generic.websocket import AsyncWebsocketConsumer
from ecs import Game


class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.game = Game()  # твоя уже реализованная логика
        await self.accept()
        await self.send_game_state()

    async def disconnect(self, close_code):
        # Можно сохранить состояние игры при необходимости
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        command = data.get('command')
        if command:
            self.game.process_command(command)  # вызывает твою игровую систему
            await self.send_game_state()

    async def send_game_state(self):
        # Получим текущее состояние из твоей логики
        output = self.game.get_render_output()  # ты можешь сделать этот метод
        await self.send(text_data=json.dumps({
            'output': output
        }))