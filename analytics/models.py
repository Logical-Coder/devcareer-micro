"""
Analytics Service - Models
User performance, streaks, and leaderboard tracking.
"""
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class UserPerformance(TimeStampedModel):
    """Weekly/monthly aggregated performance stats per user."""

    PERIOD_CHOICES = [
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('all_time', 'All Time'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='performance_stats')
    period = models.CharField(max_length=10, choices=PERIOD_CHOICES)
    period_start = models.DateField(db_index=True)
    period_end = models.DateField()

    questions_attempted = models.IntegerField(default=0)
    questions_correct = models.IntegerField(default=0)
    tests_taken = models.IntegerField(default=0)
    average_score = models.FloatField(default=0)
    total_points = models.IntegerField(default=0)
    total_time_seconds = models.IntegerField(default=0)

    # Topic-wise breakdown
    topic_stats = models.JSONField(default=dict, blank=True)
    # e.g., {"DSA": {"attempted": 10, "correct": 8}, "SQL": {"attempted": 5, "correct": 3}}

    class Meta:
        db_table = 'user_performance'
        unique_together = ['user', 'period', 'period_start']
        indexes = [
            models.Index(fields=['period', '-total_points']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.period} ({self.period_start})"


class DailyStreak(TimeStampedModel):
    """Tracks daily activity streaks."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='streaks')
    date = models.DateField(db_index=True)
    questions_solved = models.IntegerField(default=0)
    time_spent_seconds = models.IntegerField(default=0)

    class Meta:
        db_table = 'daily_streaks'
        unique_together = ['user', 'date']

    def __str__(self):
        return f"{self.user.username} - {self.date}"


class LeaderboardEntry(TimeStampedModel):
    """Cached leaderboard positions."""

    SCOPE_CHOICES = [
        ('global', 'Global'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='leaderboard_entries')
    scope = models.CharField(max_length=10, choices=SCOPE_CHOICES, db_index=True)
    rank = models.IntegerField(db_index=True)
    total_points = models.IntegerField(default=0)
    questions_solved = models.IntegerField(default=0)
    period_start = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'leaderboard_entries'
        ordering = ['rank']
        unique_together = ['user', 'scope', 'period_start']

    def __str__(self):
        return f"#{self.rank} {self.user.username} ({self.scope})"
