from django.contrib import admin
from .models import UserPerformance, DailyStreak, LeaderboardEntry


@admin.register(UserPerformance)
class UserPerformanceAdmin(admin.ModelAdmin):
    list_display = ['user', 'period', 'period_start', 'questions_attempted', 'average_score', 'total_points']
    list_filter = ['period']


@admin.register(DailyStreak)
class DailyStreakAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'questions_solved']
    date_hierarchy = 'date'


@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = ['rank', 'user', 'scope', 'total_points', 'questions_solved']
    list_filter = ['scope']
