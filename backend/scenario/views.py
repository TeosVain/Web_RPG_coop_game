from django.shortcuts import render
from scenario.models import (
    Scenario, Session, SessionHero, SessionMonster,
    ScenarioHero, ScenarioMonster, Lobby, LobbySlot
)
from scenario.serializers import ScenarioSerializer, LobbySerializer
from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.decorators import action
from django.shortcuts import redirect
from django.db import transaction
from game_engine.init_structures import init_structures

User = get_user_model()


class LobbyViewSet(viewsets.ModelViewSet): # Переделать на нормальный простомотр всез доступных лобби
    queryset = Lobby.objects.all()
    serializer_class = LobbySerializer


class ScenarioViewSet(viewsets.ModelViewSet): # необходимо установить права доступа Как минимум проверка на аутентификацию!!!!
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer

    @action(detail=True, methods=['get'])
    def start_lobby(self, request, pk=None):
        scenario = self.get_object()
        host = request.user
        max_slots = scenario.recomended_quntity_of_players
        with transaction.atomic():
            lobby = Lobby.objects.create(
                scenario=scenario,
                host=host,
                max_slots=max_slots,
                is_open=True
            )
            slots = [LobbySlot(lobby=lobby, slot_number=i+1) for i in range(max_slots)]
            LobbySlot.objects.bulk_create(slots)
        return redirect('lobby_page.html', lobby_id=lobby.id)

    @action(detail=True, methods=['get'])
    def start_session(self, request, pk=None):
        scenario = self.get_object()
        user = scenario.created_by

        with transaction.atomic():
            session = Session.objects.create(
                scenario=scenario,
                player=user,
                status='running'
            )
            # Генератор уникальных ID для существ в сессии
            session_creature_id_counter = 1
            # Создаём SessionHero
            session_heroes = []
            for hero in ScenarioHero.objects.filter(scenario=scenario):
                session_heroes.append(SessionHero(
                    session=session,
                    hero=hero.hero,
                    position_x=hero.position_x,
                    position_y=hero.position_y,
                    current_hp=hero.hero.hit_points,
                    is_alive=True,
                    session_creature_id=session_creature_id_counter
                ))
                session_creature_id_counter += 1
            SessionHero.objects.bulk_create(session_heroes)

            # Создаём SessionMonster
            session_monsters = []
            for monster in ScenarioMonster.objects.filter(scenario=scenario):
                session_monsters.append(SessionMonster(
                    session=session,
                    monster=monster.monster,
                    position_x=monster.position_x,
                    position_y=monster.position_y,
                    current_hp=monster.monster.hit_points,
                    is_alive=True,
                    session_creature_id=session_creature_id_counter
                ))
                session_creature_id_counter += 1
            SessionMonster.objects.bulk_create(session_monsters)
            init_structures(session)
        return redirect('session_game_page', session_id=session.id)
    
# ----- Temporary functions - later will be API only -----

def session_game_page(request, session_id): #врменные функции - потом будет api только
    return render(request, 'game/session_page.html', {'session_id': session_id})

def lobby_game_page(request, lobby_id):
    return render(request, 'game/lobby_page.html', {'lobby_id': lobby_id})