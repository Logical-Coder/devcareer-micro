from django.contrib import admin
from .models import User, UserProfile, UserSkill, UserActivityLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'username', 'is_email_verified', 'is_active', 'date_joined']
    list_filter = ['is_email_verified', 'is_active', 'is_staff']
    search_fields = ['email', 'username']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'experience_level', 'career_goal', 'is_premium', 'total_points', 'streak_days']
    list_filter = ['experience_level', 'career_goal', 'is_premium']
    search_fields = ['user__email', 'user__username']


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'proficiency']
    list_filter = ['proficiency']


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity_type', 'created_at']
    list_filter = ['activity_type']
    date_hierarchy = 'created_at'
