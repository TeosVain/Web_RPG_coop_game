from django.shortcuts import render
from scenario.models import Scenario, Session, SessionHero, SessionMonster, ScenarioHero, ScenarioMonster
from scenario.serializers import ScenarioSerializer
from rest_framework import viewsets
from rest_framework.decorators import action
from django.shortcuts import redirect
from django.db import transaction
from game_engine.init_structures import init_structures
from rest_framework.permissions import IsAuthenticated

class ScenarioViewSet(viewsets.ModelViewSet):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer
    permission_classes = [IsAuthenticated]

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
    

def session_game_page(request, session_id):
    return render(request, 'game/session_page.html', {'session_id': session_id})