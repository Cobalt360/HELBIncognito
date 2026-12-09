from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
)
from .models import Match, MatchPlayer, Round, Message, Vote, RoundUsername
from random import choice
from string import ascii_letters, digits

USERNAME_LENGTH = 10


def home(request):
    context = {
        'matches': Match.objects.all()
    }
    return render(request, 'incognitoWebsite/home.html', context)

class MatchListView(ListView):
    model = Match
    template_name = 'incognitoWebsite/home.html'  # <app>/<model>_<viewtype>.html
    context_object_name = 'matches'
    ordering = ['-date_posted']
    paginate_by = 5

class MatchDetailView(DetailView):
    model = Match

class MatchCreateView(LoginRequiredMixin, CreateView):
    model = Match
    fields = ['title','description','round_length','number_of_rounds',
                  'chat_cooldown','chat_max_length','minimum_players']
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        start_time = timezone.now()
        rounds=[]
        for i in range(self.object.number_of_rounds):
            round_start = start_time + timezone.timedelta(
                seconds = (i * self.object.round_length * 60)  
            )
            round_end = round_start + timezone.timedelta(
                seconds = (self.object.round_length * 60)
            )
            rounds.append(
                Round(
                    match=self.object,
                    start_time=round_start,
                    end_time=round_end
                )
            )
        Round.objects.bulk_create(rounds)
        return response

class MatchUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Match
    fields = ['title','description','round_length','number_of_rounds',
                  'chat_cooldown','chat_max_length','minimum_players']

    def form_valid(self, form):
        #TODO update this logic so that all upcoming rounds respect the round time, dont affect the rounds that have already passed
        form.instance.author = self.request.user
        response = super().form_valid(form)
        return response
    
    def test_func(self):
        post = self.get_object()
        if self.request.user == post.author:
            return True
        return False


class MatchDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Match
    success_url = '/'

    def test_func(self):
        post = self.get_object()
        if self.request.user == post.author:
            return True
        return False


def about(request):
    return render(request, 'incognitoWebsite/about.html', {'title': 'About'})

@login_required
@require_http_methods(["GET", "POST"])
def match_chat(request, pk):
    match = get_object_or_404(Match, pk=pk)

    my_player = MatchPlayer.objects.filter(
        match=match,
        player=request.user.profile
    ).first()
    
    current_round = Round.objects.filter(
        match=match,
        start_time__lte=timezone.now(),
        end_time__gte=timezone.now()
    ).first()

    if current_round is None:
        return JsonResponse({"error": "There is no active round."}, status=400)

    if request.method == "GET":
        messages = []
        for message in Message.objects.filter(round__match=match).select_related("author").order_by("timestamp"):
            messages.append({
                "username": message.author.username,
                "content": message.content,
                "timestamp": message.timestamp.strftime("%H:%M"),
            })

        return JsonResponse({"messages": messages})

    action = request.POST.get("action")

    if action == "message":
        content = request.POST.get("content", "").strip()

        #TODO add signals to indicate to the user what the issue is with sending the message
        if not content:
            return JsonResponse({"error": "Message cannot be empty."}, status=400)

        if len(content) > match.chat_max_length:
            return JsonResponse({"error": "Message is too long."}, status=400)

        my_player, created = MatchPlayer.objects.get_or_create(
            match=match,
            player=request.user.profile
        )

        round_username, round_username_created = RoundUsername.objects.get_or_create(
            round=current_round,
            matchPlayer=my_player,
            defaults={
                "username": generate_random_username(USERNAME_LENGTH)
            }
        )
            
        Message.objects.create(
            round=current_round,
            author=round_username,
            content=content,
        )
        
        return JsonResponse({"success": True})

    elif action == "vote":
        voted_id = request.POST.get("voted_id")

        voted_player = get_object_or_404(
            MatchPlayer,
            pk=voted_id,
            match=match
        )

        if voted_player == my_player:
            return JsonResponse(
                {"error": "You cannot vote for yourself."},
                status=400
            )

        Vote.objects.update_or_create(
            round=current_round,
            voter=my_player,
            defaults={'voted':voted_player}
        )

        return JsonResponse({"success": True})

    return JsonResponse({"error": "Invalid action."}, status=400)


def generate_random_username(length):
    username = ""
    for i in range(length):
        username += username.join(choice(ascii_letters+digits))
    return username