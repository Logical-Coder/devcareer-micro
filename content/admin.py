"""
Content Service - Admin Configuration

Registers content models with Django admin and configures the admin interface.
Includes INLINE models for nested editing (modules within courses, lessons within modules).

ADMIN FEATURES:
  - TabularInline → edit related objects inline (no separate page)
  - prepopulated_fields → auto-generate slug from title
  - list_display → columns in the admin list view
  - list_filter → sidebar filters
"""

from django.contrib import admin
from .models import (
    Tag, Category, Course, Module, Lesson,
    Enrollment, Roadmap, RoadmapStep,
)


# ── Inline Models ──
# Inline = edit related objects ON THE SAME PAGE as the parent object
# Instead of creating modules separately, you can add them while editing a course

class ModuleInline(admin.TabularInline):
    """Edit modules directly inside the Course admin page.
    
    TabularInline = shows fields in a compact TABLE layout
    StackedInline = shows fields in a VERTICAL layout (takes more space)
    """
    model = Module       # The model to display inline
    extra = 1            # Show 1 empty row for adding a new module
    # You can increase 'extra' to show more empty rows


class LessonInline(admin.TabularInline):
    """Edit lessons directly inside the Module admin page."""
    model = Lesson
    extra = 1


class RoadmapStepInline(admin.TabularInline):
    """Edit steps directly inside the Roadmap admin page."""
    model = RoadmapStep
    extra = 1


# ── Model Registration ──

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'color']
    # prepopulated_fields auto-fills 'slug' as you type 'name'
    # e.g., typing "System Design" → slug auto-fills "system-design"
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ['is_active']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'access_level', 'enrollment_count', 'is_published']
    list_filter = ['difficulty', 'access_level', 'is_published', 'category']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    # inlines = show Module editing form WITHIN the Course edit page
    inlines = [ModuleInline]
    # filter_horizontal = widget for M2M fields (dual-panel selector for tags)
    filter_horizontal = ['tags']


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order']
    list_filter = ['course']
    # Show Lesson inline within Module editing page
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'content_type', 'duration_minutes', 'order', 'is_free']
    list_filter = ['content_type', 'is_free']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'progress', 'created_at', 'completed_at']
    list_filter = ['course']
    search_fields = ['user__email', 'course__title']


@admin.register(Roadmap)
class RoadmapAdmin(admin.ModelAdmin):
    list_display = ['title', 'difficulty', 'estimated_weeks', 'is_published']
    list_filter = ['difficulty', 'is_published']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [RoadmapStepInline]


@admin.register(RoadmapStep)
class RoadmapStepAdmin(admin.ModelAdmin):
    list_display = ['title', 'roadmap', 'week_number', 'order']
    list_filter = ['roadmap']
