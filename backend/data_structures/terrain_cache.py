# import redis
# import pickle
# from data_structures.maps_data import TerrainData
# from maps.models import Terrain
# from config.settings import REDIS_HOST, REDIS_PORT

# class TerrainCache:
#     REDIS_KEY = "terrain_cache"

#     def __init__(self):
#         self.redis = redis.Redis(
#             host=REDIS_HOST,
#             port=REDIS_PORT
#         )

#     def build_cache(self):
#         """Загружает все террейны из БД и сохраняет в Redis бессрочно"""
#         terrain_qs = Terrain.objects.all()
#         terrain_dict = {
#             t.id: TerrainData(
#                 id=t.id,
#                 name=t.name,
#                 sprite=str(t.sprite.url) if t.sprite else None,
#                 is_rigit=t.is_rigit,
#                 slow_down_factor=t.slow_down_factor,
#             )
#             for t in terrain_qs
#         }

#         # Сохраняем словарь целиком
#         self.redis.set(self.REDIS_KEY, pickle.dumps(terrain_dict))
#         return terrain_dict

#     def get_cache(self) -> dict[int, TerrainData]:
#         """Возвращает кэшированные террейны, если есть"""
#         raw = self.redis.get(self.REDIS_KEY)
#         if raw:
#             return pickle.loads(raw)
#         return self.build_cache()
    
#     def get(self, terrain_id: int) -> TerrainData | None:
#         """Получает TerrainData по ID"""
#         raw = self.redis.get(self.REDIS_KEY)
#         if raw:
#             terrain_dict: dict[int, TerrainData] = pickle.loads(raw)
#             return terrain_dict.get(terrain_id)
#         return None

#     def clear_cache(self):
#         """Удаляет кэш (на случай, если хочешь пересоздать)"""
#         self.redis.delete(self.REDIS_KEY)