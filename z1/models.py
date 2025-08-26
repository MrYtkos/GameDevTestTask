from random import random
from django.utils import timezone
from django.db import models


class Player(models.Model):
    nickname = models.CharField(max_length=100)
    points = models.PositiveIntegerField(default=0)
    first_login = models.DateTimeField(null=True)
    last_login = models.DateTimeField(null=True)
    level = models.PositiveIntegerField(default=0)

    boosts = models.ManyToManyField('Boost', through='PlayerBoosts', related_name='players')

    def login(self):
        now = timezone.now()
        if not self.first_login:
            self.first_login = now
            self.last_login = now
            self.points += 5
            self.save()
        if self.last_login.day != now.day:
            self.points += 1
            self.last_login = now
            self.save()

    #Бустер выдаётся случайно при прохождении уровня
    def levelup(self):
        self.level += 1
        boost = Boost.objects.order_by('?').first()
        PlayerBoosts.objects.update_or_create(player=self, boost=boost,
                                              defaults={'count': models.F('count')+1},
                                              create_defaults={'player': self, 'boost': boost, 'count': 1})
        self.save()

    def add_boost(self, boost_type: str, count: int = 1):
        boost = Boost.objects.filter(type=boost_type).first()
        if not boost:
            raise ValueError(f"Boost type {boost_type} does not exist")
        PlayerBoosts.objects.update_or_create(player=self, boost=boost,
                                              defaults={'count': models.F('count')+count},
                                              create_defaults={'boost': boost, 'count': count})


#Добавил определённые типы бустов, что не было возможности опечатотся при выдаче бустера
class Boost(models.Model):
    BOOST_TYPES = [
        ('gun', 'Анигиляторная пушка'),
        ('speed', 'Скорость')
        #И т.д.
    ]
    type = models.CharField(choices=BOOST_TYPES, max_length=100, unique=True)
    description = models.TextField()


#Добавил смежную таблицу, чтобы каждому игроку можно было присвоить бустеры в разных количествах
class PlayerBoosts(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    boost = models.ForeignKey(Boost, on_delete=models.CASCADE)
    count = models.PositiveIntegerField(default=0)

