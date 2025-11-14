async def handle_map(consumer, data, session): # Функция не соответсвуют стандарту проетка, и требует рефакторинга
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
    player_data = {
        pid :{
            "name": p.name,
            "id": p.id,
            "status": p.connection_id
        }
        for pid, p in session.players.items()
    }

    await consumer.send_json({
        "type": "map_data",
        "size": session.map_data.map_size,
        "creatures": creatures_data,
        "playsers": player_data
    })