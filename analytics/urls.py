"""
Analytics Service - URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    path('performance/', views.PerformanceView.as_view(), name='performance'),
    path('streak/', views.StreakView.as_view(), name='streak'),
    path('leaderboard/', views.LeaderboardView.as_view(), name='leaderboard'),
    path('my-rank/', views.MyRankView.as_view(), name='my-rank'),
]
