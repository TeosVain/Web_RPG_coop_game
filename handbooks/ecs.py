class Entity:
    def __init__(self, entity_id=None):
        self.id = entity_id  # назначается извне
        self.components = {}

    def add_component(self, component):
        self.components[type(component)] = component

    def get_component(self, component_cls):
        return self.components.get(component_cls)


class Position:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Velocity:
    def __init__(self, dx, dy):
        self.dx = dx
        self.dy = dy


class Health:
    def __init__(self, current, max_hp):
        self.current = current
        self.max = max_hp


class MovementSystem:
    def update(self, entities):
        for entity in entities:
            pos = entity.get_component(Position)
            vel = entity.get_component(Velocity)
            if pos and vel:
                pos.x += vel.dx
                pos.y += vel.dy


class World:
    def __init__(self):
        self.entities = []
        self.systems = []
        self.entity_counter = 0  # автоинкремент

    def add_entity(self, entity):
        entity.id = self.entity_counter
        self.entity_counter += 1
        self.entities.append(entity)

    def add_system(self, system):
        self.systems.append(system)

    def update(self):
        for system in self.systems:
            system.update(self.entities)

    def get_entity_by_id(self, entity_id):
        for entity in self.entities:
            if entity.id == entity_id:
                return entity
        return None




# import sys
# import random
# import re
# import pygame
#
# # Инициализация Pygame
# pygame.init()
#
# # Константы
# TILE_SIZE = 20
# GRID_SIZE = 25
# WINDOW_WIDTH = GRID_SIZE * TILE_SIZE
# SIDEBAR_WIDTH = 300
# WINDOW_HEIGHT = GRID_SIZE * TILE_SIZE
#
# # Цвета
# WHITE = (255, 255, 255)
# BLACK = (0, 0, 0)
# BLUE = (0, 0, 255)
# GRAY = (40, 40, 40)
# GREEN = (0, 200, 0)
# RED = (200, 0, 0)
# YELLOW = (200, 200, 0)  # Цвет мертвого монстра
#
# # Шрифт и размер
# FONT_SIZE = 18
# FONT = pygame.font.SysFont(None, FONT_SIZE)
#
#
# # Базовый класс компонента
# class Component:
#     pass
#
# # Компоненты игрока и монстра
# class HealthComponent(Component):
#     def __init__(self, hp):
#         self.hp = hp
#
# class ArmourComponent(Component):
#     def __init__(self, ac):
#         self.ac = ac
#
# class PositionComponent(Component):
#     def __init__(self, x, y):
#         self.x = x
#         self.y = y
#
# class MoveSpeedComponent(Component):
#     def __init__(self, speed=5):
#         self.speed = speed
#         self.remaining = speed
#
# class AttackComponent(Component):
#     def __init__(self, attack_bonus: int, damage: str):
#         self.attack_bonus = attack_bonus
#         self.damage = damage
#
# class LootComponent(Component):
#     def __init__(self, items):
#         self.items = items  # Список предметов, выпадающих после смерти
#
# # Сущность
# class Entity:
#     def __init__(self, entity_id, symbol):
#         self.id = entity_id
#         self.symbol = symbol
#         self.components = {}
#
#     def add_component(self, component):
#         self.components[type(component)] = component
#
#     def get_component(self, component_type):
#         return self.components.get(component_type)
#
#
# # ─── Маленький «репозиторий» под БД ────────────────────────────
# # (пока читает CSV, потом заменим на запрос к PostgreSQL)
#
# import pandas as pd
#
# class MonsterRepo:
#     def __init__(self, csv_path="monsters_database.csv"):
#         self.df = pd.read_csv(csv_path)
#
#     def get_template(self, name: str) -> dict:
#         row = self.df[self.df["name"].str.lower() == name.lower()].iloc[0]
#         return row.to_dict()
#
# repo = MonsterRepo()   # создаём один экземпляр при импорте
#
# # Генератор сущности из шаблона
# def entity_from_template(template: dict, eid: str) -> Entity:
#     e = Entity(eid, 'M')
#     e.add_component(HealthComponent(template["hp_avg"]))
#     e.add_component(ArmourComponent(template["ac"]))
#     e.add_component(MoveSpeedComponent(eval(template["speed"])["walk"] // 5))
#     # передаём И бонус, и строку урона
#     e.add_component(AttackComponent(
#         attack_bonus=int(template["attack_bonus"]),
#         damage=str(template["damage"])
#     ))
#     return e
# # ───────────────────────────────────────────────────────────────
#
#
#
# # Карта 25x25
# class GameMap:
#     def __init__(self, width=25, height=25):
#         self.width = width
#         self.height = height
#         self.grid = [['.' for _ in range(width)] for _ in range(height)]
#         self.generate_walls()
#
#     def generate_walls(self):
#         for _ in range(int(self.width * self.height * 0.15)):
#             x, y = random.randint(0, self.width - 1), random.randint(0, self.height - 1)
#             self.grid[y][x] = '#'
#
#     def find_empty_position(self):
#         while True:
#             x, y = random.randint(0, self.width - 1), random.randint(0, self.height - 1)
#             if self.grid[y][x] == '.':
#                 return x, y
#
#     def update_entity_position(self, entity, new_x, new_y):
#         pos = entity.get_component(PositionComponent)
#         if pos:
#             self.grid[pos.y][pos.x] = '.'
#             pos.x, pos.y = new_x, new_y
#             self.grid[new_y][new_x] = entity.symbol
#
#
# # Система движения
# class MovementSystem:
#     def process(self, entity, direction, game_map, game_log):
#         pos = entity.get_component(PositionComponent)
#         move_speed = entity.get_component(MoveSpeedComponent)
#         if not pos or not move_speed:
#             return
#         if move_speed.remaining <= 0:
#             game_log.append("Нет очков движения! Заверши ход (E).")
#             return
#
#         new_x, new_y = pos.x, pos.y
#         if direction == 'w':
#             new_y -= 1
#         elif direction == 's':
#             new_y += 1
#         elif direction == 'a':
#             new_x -= 1
#         elif direction == 'd':
#             new_x += 1
#
#         if 0 <= new_x < game_map.width and 0 <= new_y < game_map.height and game_map.grid[new_y][new_x] == '.':
#             game_map.update_entity_position(entity, new_x, new_y)
#             move_speed.remaining -= 1
#             game_log.append(f"Сделан шаг. Осталось {move_speed.remaining}.")
#
#
# # Система атаки
# class AttackSystem:
#     def roll_damage(self, damage_str):
#         match = re.match(r'(\d+)d(\d+)', damage_str)
#         if not match:
#             raise ValueError(f"Неверный формат урона: {damage_str}")
#         num_dice, dice_sides = map(int, match.groups())
#         return sum(random.randint(1, dice_sides) for _ in range(num_dice))
#
#     def process(self, attacker, direction, game_map, game_log, potential_targets):
#         pos = attacker.get_component(PositionComponent)
#         attack = attacker.get_component(AttackComponent)
#         move_speed = attacker.get_component(MoveSpeedComponent)
#         if not pos or not attack or not move_speed:
#             return
#
#         if move_speed.remaining < 3:
#             game_log.append("Недостаточно очков движения для атаки!")
#             return
#
#         # Определяем координаты цели
#         target_x, target_y = pos.x, pos.y
#         if direction == 'w':
#             target_y -= 1
#         elif direction == 's':
#             target_y += 1
#         elif direction == 'a':
#             target_x -= 1
#         elif direction == 'd':
#             target_x += 1
#
#         # Поиск цели по координатам
#         for target in potential_targets:
#             target_pos = target.get_component(PositionComponent)
#             if target_pos and target_pos.x == target_x and target_pos.y == target_y:
#                 health = target.get_component(HealthComponent)
#                 armour = target.get_component(ArmourComponent)
#                 if health and armour:
#                     ac = armour.ac
#                     attack_roll = random.randint(1, 20) + attack.attack_bonus
#
#                     if attack_roll >= ac:
#                         damage = self.roll_damage(attack.damage)
#                         health.hp -= damage
#                         move_speed.remaining -= 3
#                         game_log.append(
#                             f"{attacker.id} атаковал {target.id} (бросок атаки: {attack_roll} против AC {ac}), нанёс {damage} урона! Осталось HP: {health.hp}"
#                         )
#                     else:
#                         move_speed.remaining -= 3
#                         game_log.append(
#                             f"{attacker.id} атаковал {target.id} (бросок атаки: {attack_roll} против AC {ac}) — промах!"
#                         )
#                     return
#
#         game_log.append("Атака не удалась!")
#
#
# # Основной игровой цикл
# class Game:
#     def __init__(self):
#         self.window = pygame.display.set_mode((WINDOW_WIDTH + SIDEBAR_WIDTH, WINDOW_HEIGHT))
#         pygame.display.set_caption("Rogue-like Prototype")
#         self.running = True
#         self.turn_number = 1
#         self.game_log = ["Игра началась!"]
#         self.attack_targeting = False
#
#         #подключаем систему управления монстрами
#         self.ai_system = AISystem()
#         self.death_system = DeathSystem()
#
#         #игрок
#         self.player = Entity("player", '@')
#         self.player.add_component(HealthComponent(100))
#         self.player.add_component(ArmourComponent(15))
#         self.player.add_component(PositionComponent(12, 12))
#         self.player.add_component(MoveSpeedComponent(5))
#         self.player.add_component(AttackComponent(
#             attack_bonus=5,      # пример: бонус +5
#             damage="1d8+3"       # пример: длинный меч
#             )
#         )
#
#         #карта
#         self.game_map = GameMap()
#         self.game_map.update_entity_position(self.player, 12, 12)
#
#         #Монстры: метод генерации врагов, из базы данных
#         self.monsters = []
#         self.monster_type = input("Введите тип монстра (goblin, skeleton, dire rat, wolf, cultist): ").strip().lower()
#         self.init_combat_entities(self.monster_type, amount=3)
#
#         #остальные системы, подключаем
#         self.movement_system = MovementSystem()
#         self.attack_system = AttackSystem()
#
#         self.font = pygame.font.SysFont(None, 24)
#
#
#     def init_combat_entities(self, monster_type: str, amount: int):
#         """
#         Создаёт нужное количество врагов указанного типа,
#         беря параметры из базы (repo) и расставляя на свободные клетки.
#         """
#         template = repo.get_template(monster_type)
#         for i in range(amount):
#             monster = entity_from_template(template, f"{monster_type}_{i}")
#             # ставим на свободную клетку
#             x, y = self.game_map.find_empty_position()
#             monster.add_component(PositionComponent(x, y))
#             self.game_map.update_entity_position(monster, x, y)
#             self.monsters.append(monster)
#             self.game_log.append(f"Появился враг: {monster.id} на ({x},{y})")
#
#     def run(self):
#         clock = pygame.time.Clock()
#         while self.running:
#             clock.tick(30)  # 30 FPS
#             self.handle_events()
#             self.draw()
#         pygame.quit()
#
#     def draw(self):
#         self.window.fill(BLACK)
#
#         # Рисуем карту
#         for y in range(self.game_map.height):
#             for x in range(self.game_map.width):
#                 tile = self.game_map.grid[y][x]
#                 rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
#                 if tile == '#':
#                     pygame.draw.rect(self.window, BLUE, rect)
#                 elif tile == '@':
#                     pygame.draw.rect(self.window, WHITE, rect)
#                 elif tile == 'M':
#                     pygame.draw.rect(self.window, RED, rect)
#                 elif tile == 'X':
#                     pygame.draw.rect(self.window, YELLOW, rect)  # Отображаем труп
#                 else:
#                     pygame.draw.rect(self.window, BLACK, rect)
#
#         # Рисуем боковую панель справа
#         sidebar_rect = pygame.Rect(WINDOW_WIDTH, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
#         pygame.draw.rect(self.window, GRAY, sidebar_rect)
#
#         # Отображаем информацию
#         hp_comp = self.player.get_component(HealthComponent)
#         ac_comp = self.player.get_component(ArmourComponent)
#         ms_comp = self.player.get_component(MoveSpeedComponent)
#
#         lines = [
#                     f"Ход: press E to wait, T to attack",
#                     f"Ход: {self.turn_number}",
#                     f"HP: {hp_comp.hp if hp_comp else 'N/A'}",
#                     f"AC: {ac_comp.ac if ac_comp else 'N/A'}",
#                     f"Ост. ходов: {ms_comp.remaining if ms_comp else 'N/A'}",
#                     "",
#                     "=== Журнал событий ===",
#                 ] + self.game_log[-15:]  # Показываем больше сообщений
#
#         # Отображение текста на панели
#         max_width = SIDEBAR_WIDTH - 20
#         y_offset = 10
#         for line in lines:
#             words = line.split(' ')
#             current_line = ""
#             for word in words:
#                 test_line = current_line + word + " "
#                 test_width, _ = FONT.size(test_line)
#                 if test_width > max_width:
#                     # Если строка вышла за границу — рендерим текущую и начинаем новую
#                     text_surf = FONT.render(current_line, True, WHITE)
#                     self.window.blit(text_surf, (WINDOW_WIDTH + 10, y_offset))
#                     y_offset += 16
#                     current_line = word + " "
#                 else:
#                     current_line = test_line
#             if current_line:
#                 text_surf = FONT.render(current_line, True, WHITE)
#                 self.window.blit(text_surf, (WINDOW_WIDTH + 10, y_offset))
#                 y_offset += 16
#
#         pygame.display.flip()
#
#     def handle_events(self):
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 self.running = False
#             elif event.type == pygame.KEYDOWN:
#                 if event.key == pygame.K_q:
#                     self.running = False
#                 elif event.key == pygame.K_t:
#                     self.attack_targeting = True
#                     self.game_log.append("Выберите направление атаки (WASD)")
#                 elif event.key in [pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d]:
#                     if self.attack_targeting:
#                         self.attack_system.process(self.player, pygame.key.name(event.key), self.game_map,
#                                                    self.game_log, self.monsters)  # Теперь атакуем всех монстров
#                         self.attack_targeting = False
#                     else:
#                         self.movement_system.process(self.player, pygame.key.name(event.key), self.game_map,
#                                                      self.game_log)
#                 elif event.key == pygame.K_e:
#                     self.end_turn()
#
#     def end_turn(self):
#         self.turn_number += 1
#         self.game_log.append(f"=== Ход {self.turn_number} ===")
#
#         # Обновляем очки движения игрока
#         ms = self.player.get_component(MoveSpeedComponent)
#         if ms:
#             ms.remaining = ms.speed
#
#         # Обновляем очки движения монстров и выполняем их ход
#         for monster in self.monsters:
#             ms = monster.get_component(MoveSpeedComponent)
#             if ms:
#                 ms.remaining = ms.speed
#             self.ai_system.process(monster, self.player, self.game_map, self.game_log)
#
#         self.game_log.append("Ход монстров завершен.")
#
#         # Проверяем, кто умер
#         self.death_system.process(self, self.game_map, self.game_log)
#
#
#
#
# class AISystem:
#     def __init__(self):
#         self.attack_system = AttackSystem()
#
#     def process(self, monster, player, game_map, game_log):
#         pos = monster.get_component(PositionComponent)
#         move_speed = monster.get_component(MoveSpeedComponent)
#         attack = monster.get_component(AttackComponent)
#         if not pos or not move_speed or not attack:
#             return
#
#         player_pos = player.get_component(PositionComponent)
#         if not player_pos:
#             return
#
#         dx = player_pos.x - pos.x
#         dy = player_pos.y - pos.y
#
#         # Проверка, находится ли игрок рядом
#         if abs(dx) + abs(dy) == 1:
#             if move_speed.remaining >= 3:
#                 game_log.append(f"{monster.id} атакует игрока!")
#                 direction = self.get_direction(dx, dy)
#                 self.attack_system.process(monster, direction, game_map, game_log, [player])
#                 move_speed.remaining -= 3
#             else:
#                 game_log.append(f"{monster.id} не может атаковать, недостаточно очков движения!")
#             return
#
#         # Иначе монстр двигается к игроку
#         if move_speed.remaining > 0:
#             self.move_towards(monster, player_pos, game_map, move_speed, game_log)
#
#     def get_direction(self, dx, dy):
#         if dx == 1: return 'd'
#         if dx == -1: return 'a'
#         if dy == 1: return 's'
#         if dy == -1: return 'w'
#         return ''
#
#     def move_towards(self, monster, target_pos, game_map, move_speed, game_log):
#         pos = monster.get_component(PositionComponent)
#         if not pos:
#             return
#
#         dx, dy = target_pos.x - pos.x, target_pos.y - pos.y
#         if abs(dx) > abs(dy):
#             new_x, new_y = pos.x + (1 if dx > 0 else -1), pos.y
#         else:
#             new_x, new_y = pos.x, pos.y + (1 if dy > 0 else -1)
#
#         if game_map.grid[new_y][new_x] == '.':
#             game_map.update_entity_position(monster, new_x, new_y)
#             move_speed.remaining -= 1
#             game_log.append(f"{monster.id} переместился на ({new_x}, {new_y})")
#
#
# class DeathSystem:
#     def process(self, game, game_map, game_log):
#         dead_monsters = []
#
#         for monster in game.monsters:
#             health = monster.get_component(HealthComponent)
#             if health and health.hp <= 0:
#                 game_log.append(f"{monster.id} погиб!")
#                 dead_monsters.append(monster)
#
#                 # Добавляем лут на карту
#                 loot = monster.get_component(LootComponent)
#                 if loot:
#                     game_log.append(f"Лут с {monster.id}: {', '.join(loot.items)}")
#
#         # Отмечаем мертвых монстров (но не удаляем их полностью)
#         for monster in dead_monsters:
#             pos = monster.get_component(PositionComponent)
#             if pos:
#                 game_map.grid[pos.y][pos.x] = 'X'  # Обозначаем труп на карте
#             monster.symbol = 'X'  # Меняем символ на X
#             monster.color = YELLOW  # Делаем его желтым
#             game.monsters.remove(monster)  # Удаляем из списка активных монстров
#
#         # Проверяем смерть игрока
#         player_health = game.player.get_component(HealthComponent)
#         if player_health and player_health.hp <= 0:
#             game_log.append("Вы погибли! Игра окончена.")
#             game.running = False  # Завершаем игру
#
#         # Выводим список живых и мертвых монстров в консоль
#         print("Живые монстры:", [m.id for m in game.monsters])
#         print("Мертвые монстры:", [m.id for m in dead_monsters])
#
# if __name__ == "__main__":
#     game = Game()
#     game.run()
