from django.contrib import admin
from .models import Match, MatchPlayer, Round, Message, Vote, RoundUsername

admin.site.register(Match)
admin.site.register(MatchPlayer)
admin.site.register(Round)
admin.site.register(Message)
admin.site.register(Vote)
admin.site.register(RoundUsername)
