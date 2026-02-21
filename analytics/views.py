"""
Analytics Service - Views
Performance stats, streaks, and leaderboards.
"""
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import F
from django.core.cache import cache

from .models import UserPerformance, DailyStreak, LeaderboardEntry
from .serializers import (
    UserPerformanceSerializer, DailyStreakSerializer,
    LeaderboardEntrySerializer,
)
from users.models import UserProfile


class PerformanceView(generics.ListAPIView):
    """Get authenticated user's performance stats."""
    serializer_class = UserPerformanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = UserPerformance.objects.filter(user=self.request.user)
        period = self.request.query_params.get('period')
        if period:
            queryset = queryset.filter(period=period)
        return queryset.order_by('-period_start')


class StreakView(generics.ListAPIView):
    """Get authenticated user's daily streaks (last 30 days)."""
    serializer_class = DailyStreakSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return (
            DailyStreak.objects
            .filter(user=self.request.user)
            .order_by('-date')[:30]
        )


class LeaderboardView(APIView):
    """Get leaderboard - cached for performance."""
    permission_classes = [AllowAny]

    def get(self, request):
        scope = request.query_params.get('scope', 'global')
        cache_key = f'leaderboard:{scope}'

        # Try cache first
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        # Fetch from database
        if scope == 'global':
            # Global leaderboard from UserProfile (real-time)
            top_users = (
                UserProfile.objects
                .filter(total_points__gt=0)
                .select_related('user')
                .order_by('-total_points')[:100]
            )
            data = [
                {
                    'rank': idx + 1,
                    'username': profile.user.username,
                    'total_points': profile.total_points,
                    'streak_days': profile.streak_days,
                    'avatar': profile.avatar.url if profile.avatar else None,
                }
                for idx, profile in enumerate(top_users)
            ]
        else:
            entries = (
                LeaderboardEntry.objects
                .filter(scope=scope)
                .select_related('user')
                .order_by('rank')[:100]
            )
            data = LeaderboardEntrySerializer(entries, many=True).data

        # Cache for 5 minutes
        cache.set(cache_key, data, 300)

        return Response(data)


class MyRankView(APIView):
    """Get authenticated user's rank."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response({'rank': None, 'total_points': 0})

        rank = (
            UserProfile.objects
            .filter(total_points__gt=profile.total_points)
            .count() + 1
        )

        total_users = UserProfile.objects.filter(total_points__gt=0).count()

        return Response({
            'rank': rank,
            'total_points': profile.total_points,
            'total_users': total_users,
            'percentile': round(((total_users - rank) / total_users) * 100, 1) if total_users > 0 else 0,
        })
