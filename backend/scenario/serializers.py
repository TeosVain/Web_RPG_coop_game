from rest_framework import serializers

from scenario.models import Scenario, Lobby, LobbySlot


class ScenarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scenario
        fields = '__all__'
        read_only_fields = ('created_at',)

class LobbySlotSerializer(serializers.ModelField):
    class Meta:
        model = LobbySlot
        fields = '__all__'

class LobbySerializer(serializers.ModelSerializer):
    # slots = LobbySlotSerializer(many=True, read_only=True,)

    class Meta:
        model = Lobby
        fields = '__all__'
        read_only_fields = ('created_at',)
