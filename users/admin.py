"""
Users Service - Admin Configuration

Registers models with Django's built-in admin panel (/admin/).
The admin panel provides a web interface for managing database records
WITHOUT writing code.

FEATURES USED:
  @admin.register(Model) → decorator to register a model with the admin
  list_display → columns shown in the list view
  list_filter → sidebar filters for quick filtering
  search_fields → enables a search bar that searches across specified fields
"""

from django.contrib import admin  # Django's admin module
from .models import User, UserProfile, UserSkill, UserActivityLog  # Our models


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Admin configuration for the User model.
    
    At /admin/users/user/ you'll see a table with these columns.
    """
    # Columns displayed in the list view table
    list_display = ['email', 'username', 'first_name', 'is_staff', 'date_joined']

    # Sidebar filters — click to filter users by staff status or join date
    list_filter = ['is_staff', 'is_active', 'date_joined']

    # Search bar — searches across email and username fields
    # Supports partial matching (searching 'john' matches 'john@test.com')
    search_fields = ['email', 'username']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin configuration for UserProfile."""
    list_display = ['user', 'experience_level', 'primary_goal', 'total_points', 'streak_days', 'is_premium']
    list_filter = ['experience_level', 'primary_goal', 'is_premium']
    search_fields = ['user__email', 'user__username']
    # user__email → search through the ForeignKey relationship (double underscore = JOIN)


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    """Admin configuration for UserSkill."""
    list_display = ['user', 'name', 'proficiency']
    list_filter = ['name']
    search_fields = ['user__username', 'name']


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    """Admin configuration for UserActivityLog."""
    list_display = ['user', 'action_type', 'description', 'points_earned', 'created_at']
    list_filter = ['action_type']
    search_fields = ['user__username', 'description']
