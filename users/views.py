"""
Users Service - Views
"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from .models import UserProfile, UserSkill, UserActivityLog
from .serializers import (
    UserProfileSerializer, UserSkillSerializer,
    UserActivityLogSerializer, UserDashboardSerializer,
)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Get and update the authenticated user's profile."""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class UserSkillViewSet(viewsets.ModelViewSet):
    """CRUD for user skills."""
    serializer_class = UserSkillSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserSkill.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UserActivityView(generics.ListAPIView):
    """List user's activity log."""
    serializer_class = UserActivityLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            UserActivityLog.objects
            .filter(user=self.request.user)
            .order_by('-created_at')[:50]
        )


class DashboardView(generics.RetrieveAPIView):
    """Aggregated dashboard data for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        user = request.user
        profile, _ = UserProfile.objects.get_or_create(user=user)

        # Aggregate stats
        activity_counts = (
            UserActivityLog.objects
            .filter(user=user)
            .values('activity_type')
            .annotate(count=Count('id'))
        )
        stats = {item['activity_type']: item['count'] for item in activity_counts}

        # Recent activities
        recent = UserActivityLog.objects.filter(user=user).order_by('-created_at')[:10]

        data = {
            'profile': UserProfileSerializer(profile).data,
            'total_courses_enrolled': stats.get('course_started', 0),
            'total_tests_taken': stats.get('test_attempt', 0),
            'total_questions_solved': stats.get('question_solved', 0),
            'current_streak': profile.streak_days,
            'rank': self._get_rank(profile),
            'recent_activities': UserActivityLogSerializer(recent, many=True).data,
        }
        return Response(data)

    def _get_rank(self, profile):
        """Calculate user's rank based on total points."""
        rank = (
            UserProfile.objects
            .filter(total_points__gt=profile.total_points)
            .count() + 1
        )
        return rank
