from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from config.pagination import StandardPagination
from scenario.models import (
    Scenario, Lobby, LobbySlot
)
from scenario.serializers import ScenarioSerializer, LobbySerializer

User = get_user_model()


class LobbyViewSet(viewsets.ModelViewSet):
    queryset = Lobby.objects.all()
    serializer_class = LobbySerializer


class ScenarioViewSet(
    viewsets.ModelViewSet):  # необходимо установить права доступа Как минимум проверка на аутентификацию!!!!
    queryset = Scenario.objects.all().prefetch_related(
        'monsters',
        'scenariomonster_set__monster',
    )
    serializer_class = ScenarioSerializer
    pagination_class = StandardPagination
    permission_classes = [IsAuthenticated]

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
            slots = [LobbySlot(lobby=lobby, slot_number=i + 1) for i in range(max_slots)]
            LobbySlot.objects.bulk_create(slots)
        return Response({'lobby_id': lobby.id}, status=status.HTTP_201_CREATED)
