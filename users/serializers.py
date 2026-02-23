"""
Users Service - Serializers

Serializers convert Django model instances ↔ JSON data.
They serve THREE purposes:
  1. SERIALIZE: Model instance → JSON (for API responses)
  2. DESERIALIZE: JSON → validated Python data (for creating/updating models)
  3. VALIDATE: Check that incoming data meets business rules

FLOW:
  Client sends JSON → Serializer validates → View saves to DB
  DB returns model → Serializer converts → JSON sent to client
"""

from rest_framework import serializers  # DRF's serializer framework
from .models import UserProfile, UserSkill, UserActivityLog  # Our models
from django.contrib.auth import get_user_model  # Get the custom User model

# get_user_model() returns the User class specified in AUTH_USER_MODEL setting
# This is better than importing User directly — works even if the model changes
User = get_user_model()


class UserSkillSerializer(serializers.ModelSerializer):
    """Serializes UserSkill for reading and writing skills.
    
    ModelSerializer automatically generates fields from the model.
    It's like a shortcut — instead of defining each field manually,
    it reads the model and creates matching serializer fields.
    """

    class Meta:
        model = UserSkill                      # Link to the UserSkill model
        fields = ['id', 'name', 'proficiency']  # Only expose these fields in the API
        # 'id' is read-only by default (UUID, auto-generated)
        # 'name' → CharField, mapped from model's CharField
        # 'proficiency' → IntegerField, mapped from model's IntegerField


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializes UserProfile with nested user and skills data.
    
    This is a NESTED serializer — it includes data from related models:
      - User fields (username, email) via source='user.<field>'
      - Skills list via nested UserSkillSerializer
    """

    # ── Nested User Fields ──
    # source='user.username' → follow the user ForeignKey and get the username
    # read_only=True → can't set username through this serializer (it's on User, not Profile)
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)

    # ── Nested Skills ──
    # many=True → expects a LIST of skills (one user has many skills)
    # read_only=True → skills are managed through their own endpoint, not through profile
    # source='user.skills' → follow user.skills reverse relation (UserSkill.user FK)
    skills = UserSkillSerializer(many=True, read_only=True, source='user.skills')

    class Meta:
        model = UserProfile
        fields = [
            # User fields (read-only, from nested serializer)
            'id', 'username', 'email', 'first_name', 'last_name',
            # Profile fields (editable)
            'bio', 'avatar', 'phone', 'github_url', 'linkedin_url', 'portfolio_url',
            'experience_level', 'current_role', 'target_role', 'target_company',
            'primary_goal', 'total_points', 'streak_days', 'is_premium',
            # Nested data (read-only)
            'skills',
        ]


class UserDashboardSerializer(serializers.ModelSerializer):
    """Serializer for the user dashboard — aggregates data from multiple sources.
    
    The dashboard shows a summary: user info, points, streak, recent activity.
    This serializer is READ-ONLY (no writing through the dashboard).
    """

    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    # SerializerMethodField → calls a method (get_<field_name>) to compute the value
    # Used when the value isn't a simple database column but needs computation
    recent_activity = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = [
            'username', 'email', 'experience_level', 'primary_goal',
            'total_points', 'streak_days', 'is_premium', 'recent_activity',
        ]

    def get_recent_activity(self, obj):
        """Get the 5 most recent activity log entries for this user.
        
        Args:
            obj: The UserProfile instance being serialized
        
        Returns:
            List of activity entries (dicts with type, description, points, timestamp)
        """
        # Query the last 5 activity log entries for this user
        # obj.user = the User linked to this profile
        # order_by('-created_at') = newest first
        # [:5] = limit to 5 entries (SQL LIMIT 5)
        activities = UserActivityLog.objects.filter(
            user=obj.user
        ).order_by('-created_at')[:5]

        # Manually serialize each activity entry
        # We use a list comprehension instead of a nested serializer for simplicity
        return [
            {
                'type': a.action_type,
                'description': a.description,
                'points': a.points_earned,
                'timestamp': a.created_at,
            }
            for a in activities
        ]


class UserActivitySerializer(serializers.ModelSerializer):
    """Serializes UserActivityLog entries for the activity feed."""

    class Meta:
        model = UserActivityLog
        fields = ['id', 'action_type', 'description', 'points_earned', 'metadata', 'created_at']


class UserMinimalSerializer(serializers.ModelSerializer):
    """Lightweight user serializer — only essential fields.
    
    Used when we need to include user info in other serializers
    without loading the full profile (e.g., course author, question creator).
    
    Example response:
      "author": {"id": "abc-123", "username": "john", "email": "john@test.com"}
    """

    class Meta:
        model = User
        fields = ['id', 'username', 'email']
