from django import forms
from .models import Match
from django.contrib.auth.models import User
from users.models import Profile

class MatchCreationForm(forms.ModelForm):
    class Meta:
        model = Match
        fields = ['title','description','round_length','number_of_rounds',
                  'chat_cooldown','chat_max_length','minimum_players']

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image']
