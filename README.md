# RPG Backend (Django + DRF + Channels)

---
## Дисклеймер / Disclaimer
Данный проект является учебным (pet-проектом) и создан исключительно в целях саморазвития,
обучения и демонстрации технических навыков.
Проект не используется и не предназначен для коммерческого применения, монетизации
или использования в продуктивной среде.

This project is a personal educational pet project created solely for self-development,
learning, and technical skills demonstration purposes.
The project is not intended for commercial use, monetization, or production deployment.

---
## Описание

Backend-сервис для **RPG игры**: REST API для управления сущностями (герои/монстры/карты/сценарии/пользователи) и WebSocket слой для лобби и пошаговых игровых сессий.

## Возможности

- **REST API**: версионированный API (`/api/v1/`) на Django REST Framework.
- **WebSocket-движок**: реалтайм взаимодействие игроков в лобби и в игровой сессии (Django Channels + Redis).
- **Единый протокол событий**: стандартизированные сообщения `error` / `game_error` / `action` / `update` для предсказуемой клиентской интеграции.
- **Валидация на двух уровнях**:
  - инфраструктурная (JSON, action, наличие сессии),
  - игровая (правила, достижимость, очередность хода и т.п.).
- **Документация API**: OpenAPI схема + Swagger UI/Redoc (drf-spectacular).
- **Профилирование**: подключен `django-silk` для анализа производительности.
- **Хранилище медиа/статики**: через S3-совместимое хранилище (см. переменные AWS/Yandex Object Storage).

## Стек

- **Python**: 3.12 (рекомендуется)
- **Django**: 5.x
- **DRF**: 3.x
- **Channels**: 4.x + **Redis** (channel layer + InMemoryDB)
- **PostgreSQL**: 16
- **OpenAPI**: drf-spectacular

## Архитектура проекта

### Общая схема

На высоком уровне взаимодействие выглядит так:

```text
Клиент (HTTP/WS)
   │
   ├─ HTTP → Django (views / DRF viewsets)
   │          │
   │          ├─ PostgreSQL (ORM‑модели: users, hero, monsters, maps, scenario, lobby, session)
   │          └─ S3‑хранилище (медиа/статические файлы)
   │
   └─ WebSocket → Channels (ASGI)
              │
              ├─ JWT middleware (`config.middleware.JWTAuthMiddleware`)
              ├─ WS consumers (`ws.consumers.GameSessionConsumer`, `LobbyConsumer`)
              ├─ routers (`ws.actions_handlers.actions_router`, `ws.lobby_handlers.actions_router`)
              └─ game_engine (`game_engine.*`) ↔ Redis (`SessionState` как in‑memory состояние боя)
```

### HTTP (REST)

- Входная точка: `backend/config/urls.py`.
- Базовый префикс API: `/api/v1/`.
- Основные доменные области: пользователи/аутентификация, герои, монстры, карты, сценарии.
- Документация: `/api/v1/schema/swagger-ui/` и `/api/v1/schema/redoc/` (drf-spectacular).

### WebSocket

- ASGI-приложение: `backend/config/asgi.py` (HTTP + WebSocket через `ProtocolTypeRouter`).
- WS-маршрутизация: `backend/config/routing.py`:
  - `ws/session/<session_id>/` → `GameSessionConsumer`,
  - `ws/lobby/<lobby_id>/` → `LobbyConsumer`.
- Аутентификация: `JWTAuthMiddleware` (`config.middleware`) читает JWT из `?token=` и подмешивает `user` в `scope`.
- Consumers:
  - лобби-слой (`ws/lobby_handlers/*`) работает с ORM‑моделями лобби/сценариев, создаёт сессии и инициализирует `SessionState`,
  - слой игровой сессии (`ws/actions_handlers/*` + `game_engine/*`) работает с состоянием боя в Redis и рассылает события всем участникам.

Таким образом:
- PostgreSQL отвечает за долгоживущие данные (пользователи, сущности игры, сценарии, лобби, факты начала сессий),
- Redis — за «живое» состояние боя,
- HTTP‑API — за конфигурацию и управление сущностями,
- WebSocket‑слой — за realtime‑часть (лобби и ход боя) поверх игрового движка.

## Архитектура игрового движка

Игровой движок — **отдельный доменный слой поверх Django**, который работает с состоянием боя в памяти.  
Карта, существа, инициатива, очки действия/движения представлены как структуры данных и хранятся в Redis (`SessionState`), а не напрямую в ORM-моделях.

### Ключевые идеи

- **Отделение ORM и доменного состояния**: при создании сессии данные из `scenario` и связанных моделей один раз преобразуются в `SessionState` / `CreatureData` / `MapData` / `PlayerData` и далее живут в Redis.
- **Менеджер сессий**: `SessionManager` отвечает за чтение/запись `SessionState` в Redis, TTL для очистки и атомарные обновления (через watch/multi/execute).
- **Пошаговая модель боя**: в состоянии сессии явно хранятся порядок инициативы, текущий ход и раунд, очки действия и передвижения существ.
- **Слой действий**: команды клиента обрабатываются через Action-классы (атака, передвижение, конец хода и т.п.), которые:
  - выполняют доменную валидацию (очередь хода, досягаемость, ресурсы),
  - изменяют `SessionState` и возвращают структурированный результат для отправки в WebSocket.
- **Работа с картой**: карта описана как сетка тайлов и занятых клеток, для расчёта доступных ходов используется поиск по графу с ограничениями на дальность и преграды.

## Жизненный цикл лобби и игровой сессии

### Лобби

1. **Создание лобби**  
   Через HTTP‑API создаётся лобби, к нему привязывается сценарий и хост (ORM‑модели `scenario`, `lobby`).

2. **Подключение игроков**  
   Игроки подключаются по WebSocket `ws/lobby/<lobby_id>/?token=...` к `LobbyConsumer`.  
   Через действия лобби (подключение, выбор героя, установка флага готовности, получение списка героев) заполняются слоты и формируется состав партии.

3. **Старт игры**  
   Хост отправляет команду старта.  
   Лобби‑слой создаёт ORM‑объекты `Session`, `SessionHero`, `SessionMonster` и вызывает `init_structures()`, который собирает данные из БД, формирует `SessionState` и сохраняет его в Redis.

### Игровая сессия

1. **Подключение к сессии**  
   Игроки подключаются по WebSocket `ws/session/<session_id>/?token=...` к `GameSessionConsumer`.  
   При подключении consumer отправляет событие `connected` и, если `SessionState` есть в Redis, — текущее состояние боя.

2. **Ход боя**  
   Игроки отправляют действия (`move`, `attack`, `available_moves`, `end_turn`, `get_map`) в стандартизированном формате.  
   WS‑слой через роутеры (`actions_router`) находит handler, Action‑класс обновляет `SessionState` в Redis, а результат рассылается всем участникам сессии.

3. **Завершение сессии**  
   По игровым условиям (например, победа одной из сторон) или административному решению сессия считается завершённой.  
   Состояние сессии удаляется из Redis по TTL или явным действием, а факт прохождения сессии и связанные сущности (`Session`, `SessionHero`, `SessionMonster`) остаются в PostgreSQL.

## Структура репозитория

Ключевые директории:

- `backend/config/` — настройки Django/ASGI/роутинг/ middleware.
- `backend/users/` — пользователи и авторизация (dj-rest-auth / JWT).
- `backend/hero/`, `backend/monsters/`, `backend/maps/`, `backend/scenario/` — доменные приложения.
- `backend/ws/` — WebSocket слой: consumers, роутеры действий, handlers, утилиты.
- `backend/game_engine/` — игровая логика/сессии/действия/валидаторы.
- `docker-compose*.yml` — инфраструктура (PostgreSQL/Redis) и вариант полного стека.

## Быстрый старт

### 1) Переменные окружения (.env)
В корне репозитория создайте файл `.env` (шаблона в репо нет).

Минимально необходимые переменные для локального запуска:

- `SECRET_KEY`
- `DJANGO_DEBUG` (`True`/`False`)
- `DJANGO_ALLOWED_HOSTS` (например `127.0.0.1,localhost`)
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST` (`localhost` или `db` для docker)
- `POSTGRES_PORT` (`5432`)
- `REDIS_HOST` (`localhost` или `redis` для docker)
- `REDIS_PORT` (`6379`)

Если используете S3-совместимое хранилище:

- `AWS_STORAGE_BUCKET_NAME`
- `AWS_S3_ENDPOINT_URL`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

### 2) Поднять инфраструктуру (PostgreSQL + Redis) через Docker
Должен быть установлен Docker (можно Docker Desktop).

Из корня проекта:

- Только PostgreSQL + Redis:

```bash
docker compose -f docker-compose-dev.yml up
```

- Полный стек (включая backend-сервис):

```bash
docker compose -f docker-compose.yml up
```

### 3) Локальный запуск backend (без контейнера web)
Установка зависимостей:

```bash
python3.12 -m venv venv
. venv/bin/activate
pip install -r backend/requirements.txt
```

Миграции и старт сервера (важно: `manage.py` лежит в `backend/`):

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Документация API (OpenAPI)

- Swagger UI: `/api/v1/schema/swagger-ui/`
- Redoc: `/api/v1/schema/redoc/`
- OpenAPI schema: `/api/v1/schema/`

Основные REST-разделы (v1):

- `/api/v1/auth/`
- `/api/v1/heroes/`
- `/api/v1/maps/`
- `/api/v1/monsters/`
- `/api/v1/scenarios/`

## WebSocket протокол и система сообщений

### Формат и типы событий

Во всех WebSocket-потоках используется единый формат событий:

```json
{
  "type": "session_event | lobby_event",
  "event_type": "error | game_error | action | update",
  "message": { ... }
}
```

- `session_event` — события игровой сессии (боевые действия, смена хода/раунда и т.п.).
- `lobby_event` — события лобби (подключение, выбор героя, старт игры).

Типы событий:

- `error` — ошибки протокола/соединения.
- `game_error` — ошибки игровой логики.
- `action` — результат действий игрока.
- `update` — серверные обновления состояния.

Аутентификация в WebSocket — через JWT-токен в query string:

`ws://<host>/ws/session/<session_id>/?token=<jwt>`

Подробные примеры сообщений есть в:
- `backend/ws/readme.md`
- `backend/ws/readme_shema.md`
- `ws_readme.md`

### Стандартизация и реализация

- **Централизованные утилиты** (`ws/utils.py`, `ws/lobby_handlers/utils.py`) формируют ответы (`error`, `game_error`, `action`, `update`) и отвечают за сохранение и рассылку обновлённого состояния.
- **Роутинг действий** реализован через словари `actions` / `lobby_actions`, которые маппят строковый `action` на handler; consumer проверяет `action` и возвращает стандартизированную ошибку при неизвестной команде.
- **Разделение контекстов** достигается разными группами (`session_{id}`, `lobby_{id}`) и значением поля `type`, что упрощает клиентскую обработку.

Такое устройство протокола даёт предсказуемый формат сообщений для клиента, упрощает расширение набора действий и явно фиксирует контракт между фронтендом и backend-движком.

## Тесты

В репозитории есть тесты WebSocket в `backend/tests/test_ws/`.

Запуск:

```bash
cd backend
pytest -q
```

## Примечания

- Проект рассчитан на macOS/Linux команды в примерах.
