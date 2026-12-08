from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
)
from .models import Match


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
        return super().form_valid(form)


class MatchUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Match
    fields = ['title','description','round_length','number_of_rounds',
                  'chat_cooldown','chat_max_length','minimum_players']

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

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
