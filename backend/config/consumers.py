import json
from channels.generic.websocket import AsyncWebsocketConsumer
from game_engine.session_manager import SessionManager
from game_engine.engine_prototype import move_creature, available_moves, attack


class GameSessionConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]
        self.group_name = f"session_{self.session_id}"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        await self.send(text_data=json.dumps({
            "type": "connected",
            "session_id": self.session_id
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get("action")
        manager = SessionManager()
        session = manager.get(self.session_id)

        if not session:
            await self.send(json.dumps({"type": "error", "message": "Сессия не найдена"}))
            return

        if action == "move":
            await self.handle_move(data, session, manager)

        elif action == "available_moves":
            await self.handle_available_moves(data, session)

        elif action == "attack":
            await self.handle_attack(data, session, manager)

        elif action == "get_map":
            await self.handle_map(session)

        else:
            await self.send(json.dumps({"type": "error", "message": f"Неизвестное действие: {action}"}))

    async def handle_map(self, session):
        creatures_data = {
            cid: {
                "name": c.name,
                "position": c.position,
                "is_alive": c.is_alive,
                "current_hp": c.current_hp,
                "max_hp": c.max_hp,
                "armor_class": c.armor_class,
                "initiative": c.initiative,
                "speed": c.speed,
                "attack": c.attack,
                "player_id": c.player_id,
                "abilities": c.abilities,
            }
            for cid, c in session.creatures.items()
        }

        await self.send(text_data=json.dumps({
            "type": "map_data",
            "size": session.map_data.map_size,
            "creatures": creatures_data
        }))

    async def handle_move(self, data, session, manager):
        creature_id = data.get("creature_id")
        new_position = tuple(data.get("position", []))

        success = move_creature(session, creature_id, new_position)
        if success:
            manager.save(session)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "session_event",
                    "event": "move",
                    "creature_id": creature_id,
                    "new_position": new_position,
                }
            )
        else:
            await self.send(json.dumps({
                "type": "error",
                "message": "Невозможно выполнить перемещение"
            }))

    async def handle_available_moves(self, data, session):
        creature_id = data.get("creature_id")
        moves = available_moves(session, creature_id)
        await self.send(json.dumps({
            "type": "available_moves",
            "creature_id": creature_id,
            "moves": moves
        }))

    async def handle_attack(self, data, session, manager):
        attacker_id = data.get("attacker_id")
        target_id = data.get("target_id")

        result = attack(session, attacker_id, target_id)

        if result["success"]:
            manager.save(session)  # сохраняем состояние
            # Отправляем событие всем участникам с подробной информацией
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "session_event",
                    "event": "attack",
                    "attacker_id": attacker_id,
                    "target_id": target_id,
                    "attack_roll": result["attack_roll"],
                    "attack_bonus": result.get("attack_bonus", 0),
                    "total_attack": result["total_attack"],
                    "damage_roll": result["damage_roll"],
                    "total_damage": result["total_damage"],
                }
            )
        else:
            # Отправляем событие о неудачной атаке с деталями броска
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "session_event",
                    "event": "attack_fail",
                    "attacker_id": attacker_id,
                    "target_id": target_id,
                    "attack_roll": result.get("attack_roll", 0),
                    "attack_bonus": result.get("attack_bonus", 0),
                    "total_attack": result.get("total_attack", 0),
                    "reason": result.get("reason", "unknown")
                }
            )

    async def session_event(self, event):
        await self.send(text_data=json.dumps(event))