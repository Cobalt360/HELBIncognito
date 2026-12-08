from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator

class Match(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    date_posted = models.DateTimeField(default=timezone.now)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    round_length = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(30)
        ]
    )
    number_of_rounds = models.IntegerField(
        validators=[
            MinValueValidator(1)
        ]
    )
    chat_cooldown = models.IntegerField(
        validators=[
            MinValueValidator(0)
        ]
    )
    chat_max_length = models.IntegerField(
        validators=[
            MinValueValidator(0)
        ]
    )
    minimum_players = models.IntegerField(
        validators=[
            MinValueValidator(2)
        ]
    )

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('match-detail', kwargs={'pk': self.pk})
