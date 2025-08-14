from rest_framework import serializers

from monsters.models import Monster
from config.utils import validate_abilities

#ссылка на картинку не защищена
class MonsterSerializer(serializers.ModelSerializer):
    abilities = serializers.JSONField(validators=[validate_abilities])

    class Meta:
        model = Monster
        fields = [
            "id",
            "name",
            "abilities",
            "armor_class",
            "initiative",
            "challenge_rating",
            "speed",
            "hit_points",
            "attack",
            "sprite"
        ]