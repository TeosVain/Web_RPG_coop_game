import os
import sys
import django

# Добавляем путь к корню проекта, чтобы Python знал, где искать модули
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from handbooks.models import Monster

for monster in Monster.objects.all():
    print(monster.name, monster.hp_avg)


["poison"]