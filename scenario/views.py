from rest_framework import viewsets

from scenario.models import Scenario
from scenario.serializers import ScenarioSerializer


class ScenarioViewSet(viewsets.ModelViewSet):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer