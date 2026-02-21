"""
Users Service - Models
Custom User model and Profile with skills, subscriptions, and activity tracking.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import TimeStampedModel


class User(AbstractUser):
    """Custom User model with email as the primary identifier."""
    email = models.EmailField(unique=True)
    is_email_verified = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
        ]

    def __str__(self):
        return self.email


class UserProfile(TimeStampedModel):
    """Extended profile for each user."""

    EXPERIENCE_CHOICES = [
        ('student', 'Student'),
        ('0-1', '0-1 Years'),
        ('1-3', '1-3 Years'),
        ('3-5', '3-5 Years'),
        ('5-10', '5-10 Years'),
        ('10+', '10+ Years'),
    ]

    GOAL_CHOICES = [
        ('faang', 'FAANG Preparation'),
        ('startup', 'Startup Jobs'),
        ('freelance', 'Freelancing'),
        ('switch', 'Career Switch'),
        ('growth', 'Career Growth'),
        ('learning', 'General Learning'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField(max_length=100, blank=True)
    experience_level = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, default='student')
    career_goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='learning')
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    is_premium = models.BooleanField(default=False)
    total_points = models.IntegerField(default=0, db_index=True)
    streak_days = models.IntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f"Profile: {self.user.email}"


class UserSkill(TimeStampedModel):
    """Skills associated with a user."""

    PROFICIENCY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=100)
    proficiency = models.CharField(max_length=15, choices=PROFICIENCY_CHOICES, default='beginner')

    class Meta:
        db_table = 'user_skills'
        unique_together = ['user', 'name']

    def __str__(self):
        return f"{self.user.username} - {self.name}"


class UserActivityLog(TimeStampedModel):
    """Tracks user activities for analytics."""

    ACTIVITY_CHOICES = [
        ('login', 'Login'),
        ('lesson_complete', 'Lesson Completed'),
        ('test_attempt', 'Test Attempted'),
        ('test_complete', 'Test Completed'),
        ('question_solved', 'Question Solved'),
        ('interview_booked', 'Interview Booked'),
        ('course_started', 'Course Started'),
        ('course_completed', 'Course Completed'),
        ('streak_maintained', 'Streak Maintained'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_CHOICES, db_index=True)
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'user_activity_logs'
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"
