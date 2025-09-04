📡 GameSession WebSocket API

URL:

ws://<host>/ws/session/<session_id>/


⸻

🔹 Сообщения от клиента (Client → Server)

Действие (action)	Параметры	Описание
get_map	-	Запрос текущей карты и всех существ
available_moves	creature_id: int	Запрос доступных клеток для указанного существа
move	creature_id: int, position: [x:int, y:int]	Переместить существо на указанную клетку
attack	attacker_id: int, target_id: int	Атаковать выбранного врага


⸻

🔹 Сообщения от сервера (Server → Client)

1️⃣ Подключение

{
  "type": "connected",
  "session_id": "1234"
}


⸻

2️⃣ Карта (map_data)

{
  "type": "map_data",
  "size": [5, 5],
  "creatures": {
    "1": {
      "name": "Hero",
      "position": [0,0],
      "is_alive": true,
      "current_hp": 20,
      "max_hp": 20,
      "armor_class": 15,
      "initiative": 10,
      "speed": 5,
      "attack": 6,
      "player_id": 1,
      "abilities": {"strength": 2, "dexterity": 1}
    },
    "2": {
      "name": "Monster",
      "position": [1,0],
      "is_alive": true,
      "current_hp": 15,
      "max_hp": 15,
      "armor_class": 12,
      "initiative": 8,
      "speed": 4,
      "attack": 4,
      "player_id": null,
      "abilities": {"strength": 1, "dexterity": 0}
    }
  }
}


⸻

3️⃣ Доступные ходы (available_moves)

{
  "type": "available_moves",
  "creature_id": 1,
  "moves": [[0,1], [1,0], [1,1]]
}


⸻

4️⃣ Событие перемещения (session_event)

{
  "type": "session_event",
  "event": "move",
  "creature_id": 1,
  "new_position": [1,1]
}


⸻

5️⃣ Событие успешной атаки (session_event)

{
  "type": "session_event",
  "event": "attack",
  "attacker_id": 1,
  "target_id": 2,
  "attack_roll": 15,
  "attack_bonus": 2,
  "total_attack": 17,
  "damage_roll": 4,
  "total_damage": 6
}


⸻

6️⃣ Событие неудачной атаки (session_event)

{
  "type": "session_event",
  "event": "attack_fail",
  "attacker_id": 1,
  "target_id": 2,
  "attack_roll": 10,
  "attack_bonus": 2,
  "total_attack": 12,
  "reason": "target_not_adjacent"
}


⸻

7️⃣ Ошибка (error)

{
  "type": "error",
  "message": "Сессия не найдена"
}


map_data: {(0,0):[1, 2], (0,1):[2, None]}
