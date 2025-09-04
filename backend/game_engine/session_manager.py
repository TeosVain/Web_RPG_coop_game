import redis
import pickle
from data_structures.main_data import SessionState
from config.settings import REDIS_HOST, REDIS_PORT


class SessionManager:
    '''Менеджер сессий, использующий Redis для хранения состояния сессий.
    Способен сохранять, извлекать и удалять сессии.
    '''
    def __init__(self):
        self.redis = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT
        )
        self.TTL = 36000

    def save(self, session: SessionState):
        key = f"session:{session.session_id}"
        self.redis.set(key, pickle.dumps(session), ex=self.TTL)

    def get(self, session_id: int) -> SessionState | None:
        key = f"session:{session_id}"
        raw = self.redis.get(key)
        if raw:
            return pickle.loads(raw)
        return None

    def delete(self, session_id: int):
        key = f"session:{session_id}"
        self.redis.delete(key)

    def exists(self, session_id: int) -> bool:
        return self.redis.exists(f"session:{session_id}") > 0