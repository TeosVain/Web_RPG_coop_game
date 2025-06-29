from django.db import models

from users.models import User


# Модель расы
class Race(models.Model):
    name = models.CharField(max_length=100)  # Название расы, например: "Человек", "Эльф"
    description = models.TextField()  # Описание расы (характеристики, особенности)

    # Бонусы к характеристикам
    strength_bonus = models.IntegerField(default=0)  # Бонус к силе персонажа
    speed_bonus = models.IntegerField(default=30)  # Бонус к скорости персонажа в футах (по умолчанию 30)
    dexterity_bonus = models.IntegerField(default=0)  # Бонус к ловкости
    intelligence_bonus = models.IntegerField(default=0)  # Бонус к интеллекту
    wisdom_bonus = models.IntegerField(default=0)  # Бонус к мудрости
    charisma_bonus = models.IntegerField(default=0)  # Бонус к харизме

    def __str__(self):
        return self.name


# Модель класса
class Class(models.Model):
    name = models.CharField(max_length=100)  # Название класса, например: "Воин", "Маг"
    primary_stat = models.CharField(
        max_length=50)  # Основная характеристика для этого класса (например, "Сила" для воина)

    # Бонусы классовых характеристик
    strength_bonus = models.IntegerField(default=0)  # Бонус к силе от класса
    speed_bonus = models.IntegerField(default=0)  # Бонус к скорости от класса
    dexterity_bonus = models.IntegerField(default=0)  # Бонус к ловкости от класса
    intelligence_bonus = models.IntegerField(default=0)  # Бонус к интеллекту от класса
    wisdom_bonus = models.IntegerField(default=0)  # Бонус к мудрости от класса
    charisma_bonus = models.IntegerField(default=0)  # Бонус к харизме от класса

    def __str__(self):
        return self.name


# Модель героя (персонажа)
class Hero(models.Model):
    user = models.ForeignKey(User, related_name='heroes', on_delete=models.CASCADE)  # Связь с игроком
    name = models.CharField(max_length=100)  # Имя персонажа
    race = models.ForeignKey(Race, on_delete=models.CASCADE)  # Раса персонажа (связь с моделью Race)
    hero_class = models.ForeignKey(Class, on_delete=models.CASCADE)  # Класс персонажа (связь с моделью Class)

    # Характеристики персонажа
    level = models.IntegerField(default=1)  # Уровень персонажа (по умолчанию 1)
    strength = models.IntegerField(default=0)  # Сила персонажа
    dexterity = models.IntegerField(default=0)  # Ловкость персонажа
    intelligence = models.IntegerField(default=0)  # Интеллект персонажа
    wisdom = models.IntegerField(default=0)  # Мудрость персонажа
    charisma = models.IntegerField(default=0)  # Харизма персонажа
    hit_points = models.IntegerField(default=0)  # Очки жизни персонажа (рассчитываются на основе hit_dice)
    speed = models.IntegerField(default=30)  # Скорость персонажа в футах (по умолчанию 30)

    # Позиционирование героя на карте
    x = models.IntegerField(default=0)  # Координата X на карте
    y = models.IntegerField(default=0)  # Координата Y на карте

    def __str__(self):
        return self.name

    # Метод для применения бонусов от класса
    def apply_class_bonuses(self):
        """Метод для применения бонусов от класса."""
        self.strength += self.hero_class.strength_bonus  # Применяем бонус к силе от класса
        self.dexterity += self.hero_class.dexterity_bonus  # Применяем бонус к ловкости от класса
        self.intelligence += self.hero_class.intelligence_bonus  # Применяем бонус к интеллекту от класса
        self.wisdom += self.hero_class.wisdom_bonus  # Применяем бонус к мудрости от класса
        self.charisma += self.hero_class.charisma_bonus  # Применяем бонус к харизме от класса
        self.speed += self.hero_class.speed_bonus  # Применяем бонус к скорости от класса

    # Метод для применения бонусов от расы
    def apply_race_bonuses(self):
        """Метод для применения бонусов от расы."""
        self.strength += self.race.strength_bonus  # Применяем бонус к силе от расы
        self.dexterity += self.race.dexterity_bonus  # Применяем бонус к ловкости от расы
        self.intelligence += self.race.intelligence_bonus  # Применяем бонус к интеллекту от расы
        self.wisdom += self.race.wisdom_bonus  # Применяем бонус к мудрости от расы
        self.charisma += self.race.charisma_bonus  # Применяем бонус к харизме от расы
        self.speed += self.race.speed_bonus  # Применяем бонус к скорости от расы

    # Метод для применения всех бонусов и расчета здоровья
    def apply_bonuses(self):
        """Метод для применения всех бонусов."""
        self.apply_race_bonuses()  # Применяем бонусы от расы
        self.apply_class_bonuses()  # Применяем бонусы от класса
        self.save()  # Сохраняем изменения в базе данных
