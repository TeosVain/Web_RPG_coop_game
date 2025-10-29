import pytest

from django.db import transaction
from scenario.models import Lobby, LobbySlot, Scenario, ScenarioMonster 
from maps.models import Map, Tile, Terrain, Object
from monsters.models import Monster
from config.asgi import application


# User fixture
@pytest.fixture
def test_user(transactional_db, django_user_model):
    user = django_user_model.objects.create_user(username="testuser", password="pass")
    return user

@pytest.fixture
def test_another_user(transactional_db, django_user_model):
    user = django_user_model.objects.create_user(username="test_another_user", password="pass", email="another@mail.ru")
    return user

@pytest.fixture
def test_host_user(transactional_db, django_user_model):
    host_user = django_user_model.objects.create_user(
        username="hostuser", password="password", email="host@mail.ru"
    )
    return host_user

@pytest.fixture
def test_multiple_users(transactional_db, django_user_model):
    users = []
    for i in range(4):
        user = django_user_model.objects.create_user(
            username=f"user{i}", password="password", email=f"email{i}@mail.ru"
        )
        users.append(user)
    return users

@pytest.fixture
def create_host_connection(test_host_user, transactional_db, lobby_with_slots):
    from channels.testing import WebsocketCommunicator
    from config.middleware import JWTAuthMiddlewareStack
    from django.conf import settings
    import jwt
    lobby_id = lobby_with_slots.id
    def _create_connection(lobby_id):
        token = jwt.encode(
            {"user_id": test_host_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_id}/?token={token}"
        communicator = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        return communicator
    return _create_connection(lobby_id)

# Monster fixture
@pytest.fixture
def test_monster(transactional_db):
    return Monster.objects.create(
        name="Test Monster",
        armor_class=12,
        initiative=1,
        challenge_rating=0.5,
        speed=30,
        hit_points=10,
        attack=6,
        attack_range=1
    )

# Map and related models fixtures
@pytest.fixture
def test_map(transactional_db):
    return Map.objects.create(name="Test Map", width=10, height=10)

@pytest.fixture
def test_terrain(transactional_db):
    return Terrain.objects.create(name="Grass", is_rigit=True, slow_down_factor=1.0)

@pytest.fixture
def test_object(transactional_db):
    return Object.objects.create(name="Rock", is_passable=False, block_vision=True)

@pytest.fixture
def test_tile(transactional_db, test_map, test_terrain, test_object):
    return Tile.objects.create(
        map=test_map,
        x=0,
        y=0,
        terrain=test_terrain,
        object=test_object
    )

#Scenario fixture

@pytest.fixture
def test_scenario(transactional_db, test_map, test_monster, test_user):
    scenario = Scenario.objects.create(
        name="Test Scenario",
        description="This is a test scenario",
        map=test_map,
        danger_level=4,
        recomended_quntity_of_players=4,
        created_by=test_user
    )
    ScenarioMonster.objects.create(
        scenario=scenario,
        monster=test_monster,
        position_x=0,
        position_y=0
    )
    return scenario


@pytest.fixture
def lobby_with_slots(transactional_db, test_host_user, test_scenario):
    with transaction.atomic():
        lobby = Lobby.objects.create(
            scenario=test_scenario,
            host=test_host_user,
            max_slots=test_scenario.recomended_quntity_of_players,
            is_open=True
        )
        slots = [
            LobbySlot(lobby=lobby, slot_number=i+1)
            for i in range(test_scenario.recomended_quntity_of_players)
        ]
        LobbySlot.objects.bulk_create(slots)
    return lobby