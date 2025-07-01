from django.db import models
from users.models import User


# Модель расы
class Race(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название расы")  # Название расы, например: "Человек", "Эльф"
    description = models.TextField(verbose_name="Описание расы")  # Описание расы (характеристики, особенности)

    # Бонусы к характеристикам
    strength_bonus = models.IntegerField(default=0, verbose_name="Бонус к силе")  # Бонус к силе персонажа
    speed_bonus = models.IntegerField(default=30, verbose_name="Бонус к скорости")  # Бонус к скорости персонажа в футах
    dexterity_bonus = models.IntegerField(default=0, verbose_name="Бонус к ловкости")  # Бонус к ловкости
    intelligence_bonus = models.IntegerField(default=0, verbose_name="Бонус к интеллекту")  # Бонус к интеллекту
    wisdom_bonus = models.IntegerField(default=0, verbose_name="Бонус к мудрости")  # Бонус к мудрости
    charisma_bonus = models.IntegerField(default=0, verbose_name="Бонус к харизме")  # Бонус к харизме

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Раса"
        verbose_name_plural = "Расы"


# Модель класса
class Class(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название класса")  # Название класса, например: "Воин", "Маг"
    primary_stat = models.CharField(max_length=50,
                                    verbose_name="Основная характеристика")  # Основная характеристика для этого класса

    # Бонусы классовых характеристик
    strength_bonus = models.IntegerField(default=0, verbose_name="Бонус к силе от класса")  # Бонус к силе от класса
    speed_bonus = models.IntegerField(default=0,
                                      verbose_name="Бонус к скорости от класса")  # Бонус к скорости от класса
    dexterity_bonus = models.IntegerField(default=0,
                                          verbose_name="Бонус к ловкости от класса")  # Бонус к ловкости от класса
    intelligence_bonus = models.IntegerField(default=0,
                                             verbose_name="Бонус к интеллекту от класса")  # Бонус к интеллекту от класса
    wisdom_bonus = models.IntegerField(default=0,
                                       verbose_name="Бонус к мудрости от класса")  # Бонус к мудрости от класса
    charisma_bonus = models.IntegerField(default=0,
                                         verbose_name="Бонус к харизме от класса")  # Бонус к харизме от класса

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Класс"
        verbose_name_plural = "Классы"


# Модель героя (персонажа)
class Hero(models.Model):
    user = models.ForeignKey(User, related_name='heroes', on_delete=models.CASCADE,
                             verbose_name="Игрок")  # Связь с игроком
    name = models.CharField(max_length=100, verbose_name="Имя персонажа")  # Имя персонажа
    race = models.ForeignKey(Race, on_delete=models.CASCADE, verbose_name="Раса персонажа")  # Раса персонажа
    hero_class = models.ForeignKey(Class, on_delete=models.CASCADE, verbose_name="Класс персонажа")  # Класс персонажа

    # Характеристики персонажа
    level = models.IntegerField(default=1, verbose_name="Уровень персонажа")  # Уровень персонажа
    strength = models.IntegerField(default=0, verbose_name="Сила")  # Сила персонажа
    dexterity = models.IntegerField(default=0, verbose_name="Ловкость")  # Ловкость персонажа
    intelligence = models.IntegerField(default=0, verbose_name="Интеллект")  # Интеллект персонажа
    wisdom = models.IntegerField(default=0, verbose_name="Мудрость")  # Мудрость персонажа
    charisma = models.IntegerField(default=0, verbose_name="Харизма")  # Харизма персонажа
    hit_points = models.IntegerField(default=0, verbose_name="Очки жизни")  # Очки жизни персонажа
    speed = models.IntegerField(default=30, verbose_name="Скорость")  # Скорость персонажа в футах

    # Позиция героя на карте
    x = models.IntegerField(default=0, verbose_name="Координата X")  # Координата X на карте
    y = models.IntegerField(default=0, verbose_name="Координата Y")  # Координата Y на карте

    def __str__(self):
        return self.name

    # Метод для применения бонусов от класса
    def apply_class_bonuses(self):
        self.strength += self.hero_class.strength_bonus
        self.dexterity += self.hero_class.dexterity_bonus
        self.intelligence += self.hero_class.intelligence_bonus
        self.wisdom += self.hero_class.wisdom_bonus
        self.charisma += self.hero_class.charisma_bonus
        self.speed += self.hero_class.speed_bonus

    # Метод для применения бонусов от расы
    def apply_race_bonuses(self):
        self.strength += self.race.strength_bonus
        self.dexterity += self.race.dexterity_bonus
        self.intelligence += self.race.intelligence_bonus
        self.wisdom += self.race.wisdom_bonus
        self.charisma += self.race.charisma_bonus
        self.speed += self.race.speed_bonus

    # Метод для применения всех бонусов
    def apply_bonuses(self):
        self.apply_race_bonuses()
        self.apply_class_bonuses()

    # Сохраняем все данные
    def save(self, *args, **kwargs):

        self.apply_bonuses()
        super(Hero, self).save(*args, **kwargs)  # Сохраняем объект

    class Meta:
        verbose_name = "Герой"
        verbose_name_plural = "Герои"
