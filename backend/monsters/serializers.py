from rest_framework import serializers

from monsters.models import Monster
from config.utils import validate_abilities


class MonsterSerializer(serializers.ModelSerializer):
    abilities = serializers.JSONField(validators=[validate_abilities])
    ability_modifiers = serializers.SerializerMethodField()

    class Meta:
        model = Monster
        fields = [
            "id",
            "name",
            "abilities",
            "ability_modifiers",
            "armor_class",
            "initiative",
            "challenge_rating",
            "speed",
            "hit_points",
            "attack",
        ]
        read_only_fields = ["ability_modifiers"]

    def get_ability_modifiers(self, obj):
        """Считает модификаторы по D&D правилам: (значение - 10) // 2"""
        return {
            key: (value - 10) // 2
            for key, value in obj.abilities.items()
        }