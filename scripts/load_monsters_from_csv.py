import csv
import os
import django
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from monsters.models import Monster


CSV_PATH = "data/monsters_database.csv"  # путь к CSV-файлу


def load_monsters_from_csv():
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        count = 0
        for row in reader:
            monster = Monster(
                name=row["name"],
                type=row["type"],
                size=row.get("size") or None,
                alignment=row.get("alignment") or None,
                languages=row.get("languages") or None,
                cr=float(row.get("cr") or 0),
                hp_avg=int(row.get("hp_avg") or 0),
                hp_formula=row.get("hp_formula") or "",
                ac=int(row.get("ac") or 0),
                speed=eval(row.get("speed") or "{}"),
                stats_json=eval(row.get("stats_json") or "{}"),
                skills=eval(row.get("skills") or "{}"),
                senses=eval(row.get("senses") or "{}"),
                immunities=eval(row.get("immunities") or "[]"),
                resistances=eval(row.get("resistances") or "[]"),
                vulnerabilities=eval(row.get("vulnerabilities") or "[]"),
                traits_json=eval(row.get("traits_json") or "[]"),
                actions_json=eval(row.get("actions_json") or "[]"),
                loot_rewards=eval(row.get("loot_rewards") or "{}"),
                ai_logic_json=eval(row.get("ai_logic_json") or "{}"),
            )
            monster.save()
            count += 1

        print(f"✅ Загружено монстров: {count}")


if __name__ == "__main__":
    load_monsters_from_csv()
