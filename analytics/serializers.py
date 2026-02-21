"""
Analytics Service - Serializers
"""
from rest_framework import serializers
from .models import UserPerformance, DailyStreak, LeaderboardEntry


class UserPerformanceSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    accuracy = serializers.SerializerMethodField()

    class Meta:
        model = UserPerformance
        fields = [
            'id', 'username', 'period', 'period_start', 'period_end',
            'questions_attempted', 'questions_correct', 'accuracy',
            'tests_taken', 'average_score', 'total_points',
            'total_time_seconds', 'topic_stats',
        ]

    def get_accuracy(self, obj):
        if obj.questions_attempted > 0:
            return round((obj.questions_correct / obj.questions_attempted) * 100, 1)
        return 0


class DailyStreakSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyStreak
        fields = ['id', 'date', 'questions_solved', 'time_spent_seconds']


class LeaderboardEntrySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = LeaderboardEntry
        fields = ['rank', 'username', 'avatar', 'total_points', 'questions_solved']

    def get_avatar(self, obj):
        if hasattr(obj.user, 'profile') and obj.user.profile.avatar:
            return obj.user.profile.avatar.url
        return None
