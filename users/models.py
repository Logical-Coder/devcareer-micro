"""
Users Service - Models

This module defines the custom User model and related models for profiles,
skills, and activity tracking.

CUSTOM USER MODEL:
  Django's built-in User uses USERNAME for login. We override it to use EMAIL
  because modern apps authenticate by email, not username.

MODEL RELATIONSHIPS:
  User ──1:1──→ UserProfile  (auto-created via signal in signals.py)
  User ──1:N──→ UserSkill    (many skills per user)
  User ──1:N──→ UserActivityLog (activity history)
"""

from django.db import models                                  # Django ORM
from django.contrib.auth.models import AbstractUser            # Base user class to extend
from django.conf import settings                               # For AUTH_USER_MODEL reference
from core.models import TimeStampedModel                       # Our custom base with UUID + timestamps


class User(AbstractUser):
    """Custom User model — uses EMAIL as the primary login identifier.
    
    AbstractUser gives us: username, first_name, last_name, email,
    password, is_staff, is_active, is_superuser, date_joined, last_login
    
    WE OVERRIDE:
      - email → make it unique and required (used for login)
      - USERNAME_FIELD → changed from 'username' to 'email'
      - id → UUID instead of auto-incrementing integer
    
    WHY CUSTOM USER?
      1. Email-based login (industry standard)
      2. UUID primary key (security and scalability)
      3. Can add custom fields later without complex migrations
    """

    import uuid  # For generating unique IDs

    # Override the default auto-increment integer ID with UUID
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Make email unique and required (AbstractUser has email but it's NOT unique by default)
    # db_index=True → create a database index for fast email lookups during login
    email = models.EmailField(unique=True, db_index=True)

    # USERNAME_FIELD defines which field is used for authentication
    # Instead of: User.objects.authenticate(username='john', password='...')
    # We use:     User.objects.authenticate(email='john@example.com', password='...')
    USERNAME_FIELD = 'email'

    # REQUIRED_FIELDS = fields asked for when running createsuperuser command
    # (email is already required because it's USERNAME_FIELD)
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'  # Explicit table name instead of Django's default 'users_user'

    def __str__(self):
        # String representation shown in admin panel and debug output
        return self.email


class UserProfile(TimeStampedModel):
    """Extended profile data for each user.
    
    Separated from User to follow the Single Responsibility Principle:
      User model → authentication (email, password)
      UserProfile → application data (bio, avatar, experience, points)
    
    Auto-created when a User is created (via signal in users/signals.py).
    Accessed via: user.profile (reverse relation from OneToOneField)
    """

    # ── User Link ──
    # OneToOneField = one profile per user, one user per profile
    # on_delete=CASCADE → if user is deleted, delete their profile too
    # related_name='profile' → access via user.profile (instead of user.userprofile)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')

    # ── Profile Info ──
    bio = models.TextField(blank=True)              # Short biography (blank=True → optional)
    avatar = models.ImageField(upload_to='avatars/', blank=True)  # Profile photo, saved to media/avatars/
    phone = models.CharField(max_length=15, blank=True)           # Phone number
    github_url = models.URLField(blank=True)        # GitHub profile link
    linkedin_url = models.URLField(blank=True)      # LinkedIn profile link
    portfolio_url = models.URLField(blank=True)      # Portfolio website link

    # ── Career Info ──
    EXPERIENCE_CHOICES = [
        ('student', 'Student'),
        ('fresher', 'Fresher (0-1 years)'),
        ('junior', 'Junior (1-3 years)'),
        ('mid', 'Mid-level (3-5 years)'),
        ('senior', 'Senior (5+ years)'),
    ]
    experience_level = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, default='fresher')
    current_role = models.CharField(max_length=100, blank=True)     # e.g., "Software Engineer"
    target_role = models.CharField(max_length=100, blank=True)      # e.g., "Senior SDE"
    target_company = models.CharField(max_length=100, blank=True)   # e.g., "Google"

    # ── Goals ──
    GOAL_CHOICES = [
        ('placement', 'Campus Placement'),
        ('switch', 'Job Switch'),
        ('upskill', 'Upskilling'),
        ('freelance', 'Freelancing'),
    ]
    primary_goal = models.CharField(max_length=15, choices=GOAL_CHOICES, default='placement')

    # ── Gamification ──
    # Points system to encourage practice and engagement
    total_points = models.IntegerField(default=0)    # Earned by answering questions correctly
    streak_days = models.IntegerField(default=0)     # Consecutive days of practice

    # ── Subscription ──
    is_premium = models.BooleanField(default=False)  # True if user has active paid subscription

    class Meta:
        db_table = 'user_profiles'  # Explicit table name

    def __str__(self):
        return f"{self.user.username}'s Profile"


class UserSkill(TimeStampedModel):
    """A skill that a user has or is learning.
    
    Examples: Python (90% proficiency), Django (70% proficiency)
    Used for: user profile display, course recommendations, job matching
    """

    # Which user has this skill
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='skills')

    # Skill name (e.g., "Python", "React", "System Design")
    name = models.CharField(max_length=50)

    # Self-assessed proficiency from 1 to 100 (shown as a progress bar in UI)
    proficiency = models.IntegerField(default=50)

    class Meta:
        db_table = 'user_skills'
        # unique_together = can't have duplicate skills for the same user
        # A user can't have two "Python" entries
        unique_together = ['user', 'name']

    def __str__(self):
        return f"{self.user.username} - {self.name} ({self.proficiency}%)"


class UserActivityLog(TimeStampedModel):
    """Records user actions for activity feed and analytics.
    
    Examples:
      - "enrolled in DSA Masterclass" (action_type='enrollment')
      - "completed lesson on Binary Trees" (action_type='lesson_complete')
      - "earned 30 points for solving hard question" (action_type='practice')
    
    Used for: activity feed on dashboard, engagement tracking, analytics
    """

    ACTION_CHOICES = [
        ('enrollment', 'Enrolled in Course'),         # User started a course
        ('lesson_complete', 'Completed Lesson'),      # User finished a lesson
        ('practice', 'Practice Session'),             # User practiced questions
        ('test_complete', 'Completed Test'),           # User finished a test
        ('achievement', 'Achievement Unlocked'),       # Gamification badge
    ]

    # Which user performed this action
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activity_log')

    # What type of action was performed
    action_type = models.CharField(max_length=20, choices=ACTION_CHOICES, db_index=True)

    # Human-readable description of the action
    description = models.TextField()

    # Points earned from this action (0 if none)
    points_earned = models.IntegerField(default=0)

    # Optional link to related content (JSON for flexibility)
    # e.g., {"course_id": "abc-123", "lesson_id": "def-456"}
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'user_activity_log'
        # Index for fast queries: "get all practice activities for user X"
        indexes = [
            models.Index(fields=['user', 'action_type']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.action_type}"
