"""
Users Service - Serializers
"""
from rest_framework import serializers
from .models import User, UserProfile, UserSkill, UserActivityLog


class UserSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSkill
        fields = ['id', 'name', 'proficiency', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    full_name = serializers.SerializerMethodField()
    skills = UserSkillSerializer(source='user.skills', many=True, read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            'id', 'email', 'username', 'full_name', 'bio', 'avatar',
            'phone', 'location', 'experience_level', 'career_goal',
            'github_url', 'linkedin_url', 'portfolio_url', 'resume',
            'is_premium', 'total_points', 'streak_days', 'last_active_date',
            'skills', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'is_premium', 'total_points', 'streak_days', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username


class UserDashboardSerializer(serializers.Serializer):
    """Dashboard data aggregation."""
    profile = UserProfileSerializer()
    total_courses_enrolled = serializers.IntegerField()
    total_tests_taken = serializers.IntegerField()
    total_questions_solved = serializers.IntegerField()
    current_streak = serializers.IntegerField()
    rank = serializers.IntegerField()
    recent_activities = serializers.ListField()


class UserActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserActivityLog
        fields = ['id', 'activity_type', 'description', 'metadata', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserMinimalSerializer(serializers.ModelSerializer):
    """Minimal user data for embedding in other serializers."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email']
