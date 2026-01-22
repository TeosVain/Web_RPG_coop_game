import redis
import pickle
from data_structures.main_data import SessionState
from config.settings import REDIS_HOST, REDIS_PORT
import copy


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
    

class AtomicSession:
    def __init__(self, session_id: int, manager: SessionManager):
        self.session_id = session_id
        self.manager = manager
        self.redis = manager.redis
        self.key = manager.key(session_id)

    def __enter__(self) -> SessionState:
        self.pipe = self.redis.pipeline()
        self.pipe.watch(self.key)
        raw = self.pipe.get(self.key)
        if raw is None:
            raise ValueError("Session not found")
        self.original = pickle.loads(raw)
        self.working = copy.deepcopy(self.original)
        return self.working

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            self.pipe.reset()
            return False
        try:
            self.pipe.multi()
            self.pipe.set(
                self.key,
                pickle.dumps(self.working),
                ex=self.manager.TTL
            )
            self.pipe.execute()
        except redis.WatchError:
            raise RuntimeError("Session modified concurrently")
        finally:
            self.pipe.reset()