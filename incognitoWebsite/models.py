from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import Profile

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

class MatchPlayer(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="players")
    player = models.ForeignKey(Profile, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ('match','player')
    
class Round(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="rounds")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
class Message(models.Model):
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name="messages")
    content = models.TextField()
    author = models.ForeignKey('RoundUsername', on_delete=models.CASCADE, related_name="messages")
    timestamp = models.DateTimeField(default=timezone.now)
    
class Vote(models.Model):
    round = models.ForeignKey(Round,on_delete=models.CASCADE, related_name="votes")
    voter = models.ForeignKey(MatchPlayer,on_delete=models.CASCADE, related_name="votes_cast")
    voted = models.ForeignKey(MatchPlayer,on_delete=models.CASCADE, related_name="votes_received")
    
class RoundUsername(models.Model):
    round = models.ForeignKey(Round, on_delete=models.CASCADE)
    username = models.CharField(max_length=100)
    matchPlayer = models.ForeignKey(MatchPlayer, on_delete=models.CASCADE, related_name="usernames")
