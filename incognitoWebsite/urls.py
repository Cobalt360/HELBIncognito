from django.urls import path
from .views import (
    MatchCreateView,
    MatchDeleteView,
    MatchDetailView,
    MatchListView,
    MatchUpdateView,
)
from . import views

urlpatterns = [
    path('', MatchListView.as_view(), name='incognitoWebsite-home'),
    path('match/<int:pk>/', MatchDetailView.as_view(), name='match-detail'),
    path('match/new/', MatchCreateView.as_view(), name='match-create'),
    path('match/<int:pk>/update/', MatchUpdateView.as_view(), name='match-update'),
    path('match/<int:pk>/delete/', MatchDeleteView.as_view(), name='match-delete'),
    path('about/', views.about, name='incognitoWebsite-about'),
    path('match/<int:pk>/chat/',views.match_chat,name='match-chat')
]
