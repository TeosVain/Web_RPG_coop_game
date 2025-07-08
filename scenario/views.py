import pdb
from django.db import transaction
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from scenario.models import Scenario, Session, ScenarioHero, ScenarioMonster, SessionHero, SessionMonster
from scenario.serializers import ScenarioSerializer


class ScenarioViewSet(viewsets.ModelViewSet):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer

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
            session_heroes = [
                SessionHero(
                    session=session,
                    hero=hero.hero,
                    position_x=hero.position_x,
                    position_y=hero.position_y,
                    current_hp=hero.hero.hit_points,
                    is_alive=True
                )
                for hero in ScenarioHero.objects.filter(scenario=scenario)
            ]
            SessionHero.objects.bulk_create(session_heroes)

            session_monsters = [
                SessionMonster(
                    session=session,
                    monster=monster.monster,
                    position_x=monster.position_x,
                    position_y=monster.position_y,
                    current_hp=monster.monster.hp_avg,
                    is_alive=True
                )
                for monster in ScenarioMonster.objects.filter(scenario=scenario)
            ]
            SessionMonster.objects.bulk_create(session_monsters)
        return Response({'status': 'Сессия запущен', 'session_id': session.id})