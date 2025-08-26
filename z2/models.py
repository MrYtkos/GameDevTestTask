import csv

from django.db import models
from django.db.models import Prefetch
from django.utils import timezone


class Player(models.Model):
    player_id = models.CharField(max_length=100)


class Level(models.Model):
    title = models.CharField(max_length=100)
    order = models.IntegerField(default=0)


class Prize(models.Model):
    title = models.CharField()


class PlayerLevel(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    #Сделал поле необязательным иначе получается, что при создании записи надо задать дату прохождения без самого
    # фактического прохождения уровня
    completed = models.DateField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    score = models.PositiveIntegerField(default=0)

    #Данный метод будет вызываться после прохождения уровня и факт получения призов будет отслеживаться значением
    # is_complete, что будет не явно показывать получение призов
    def assign_prize(self):
        if not self.is_completed:
            self.is_completed = True
            self.completed = timezone.now()
            #Возможно установление received в LevelPrize, но при многопользовательской игре это будет некорректно,
            # так как будто призы получили все игроки
            self.save()

    @classmethod
    def export_to_csv(cls, filename: str):
        levelprizes_prefetch = Prefetch(
            'level__levelprize_set',
            queryset=LevelPrize.objects.select_related('prize'),
            to_attr='prizes'
        )

        with open(filename, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['player_id', 'level_title', 'is_completed', 'prize_title'])

            queryset = cls.objects.select_related('player', 'level').prefetch_related(levelprizes_prefetch).iterator(
                chunk_size=1000)

            for pl in queryset:
                prize_str = ', '.join(p.prize.title for p in pl.level.prizes) if pl.level.prizes else ''
                writer.writerow([pl.player.player_id, pl.level.title, pl.is_completed, prize_str])


class LevelPrize(models.Model):
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    prize = models.ForeignKey(Prize, on_delete=models.CASCADE)
    received = models.DateField()

#Метод 1 Присваение призов. Возможно и другое решение с добавлением смежной таблицы PlayerPrize,что было бы лучше, так как позволило бы иметь
# явное присваение призов игроку, но тогда поле received в LevelPrize будет лишним
