"""
Content Service - Serializers

Serializers for courses, modules, lessons, enrollments, and roadmaps.
Uses NESTED serializers for hierarchical data.

SERIALIZER HIERARCHY:
  CourseDetailSerializer
    └── ModuleSerializer (many=True)
         └── LessonSerializer (many=True)

PATTERNS USED:
  - List vs Detail serializers (lightweight for lists, full for single items)
  - SerializerMethodField for computed values
  - Nested serializers for related data
  - Context-aware serialization (using request.user from view context)
"""

from rest_framework import serializers
from .models import (
    Tag, Category, Course, Module, Lesson,
    Enrollment, LessonProgress, Roadmap, RoadmapStep,
)


class TagSerializer(serializers.ModelSerializer):
    """Serializer for Tag model — used in course listings and filters."""

    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'color']  # Expose tag name, URL slug, and UI color


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category with course count.
    
    The course_count field shows how many courses are in each category.
    """
    # IntegerField with read_only=True → computed in the view's queryset annotation
    # This uses Django's Count() aggregation (SQL COUNT)
    course_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'course_count']


class LessonSerializer(serializers.ModelSerializer):
    """Serializer for individual lessons.
    
    Includes a dynamic 'is_completed' field that checks if the
    CURRENT USER has completed this specific lesson.
    """
    # SerializerMethodField → calls get_is_completed() to compute the value
    is_completed = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            'id', 'title', 'content_type', 'content', 'video_url',
            'duration_minutes', 'order', 'is_free', 'is_completed',
        ]

    def get_is_completed(self, obj):
        """Check if the authenticated user has completed this lesson.
        
        Args:
            obj: The Lesson instance being serialized
        
        Returns:
            True if completed, False if not (or if user is not authenticated)
        """
        # self.context['request'] → the HTTP request (passed from the view)
        # This is available because DRF passes context automatically
        request = self.context.get('request')

        # If no user is logged in, return False
        if not request or not request.user.is_authenticated:
            return False

        # Check if a LessonProgress record exists for this user + lesson
        # .exists() returns True/False without fetching the full record (efficient)
        return LessonProgress.objects.filter(
            user=request.user,
            lesson=obj,
        ).exists()


class ModuleSerializer(serializers.ModelSerializer):
    """Serializer for course modules — includes nested lessons.
    
    Each module contains a list of its lessons (ordered by 'order' field).
    """
    # Nested LessonSerializer — many=True because a module has multiple lessons
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ['id', 'title', 'description', 'order', 'lessons']


class CourseListSerializer(serializers.ModelSerializer):
    """LIGHTWEIGHT course serializer for list/browse views.
    
    Does NOT include full module/lesson data (that would be too much data
    for a list of 20+ courses). Only includes essential info for course cards.
    """
    # StringRelatedField → shows the __str__() of related objects
    # For tags: ["Python", "DSA", "React"] (tag names, not full tag objects)
    tags = serializers.StringRelatedField(many=True)

    # Show category name instead of ID
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'short_description', 'thumbnail',
            'category_name', 'tags', 'difficulty', 'access_level',
            'estimated_hours', 'enrollment_count', 'created_at',
        ]


class CourseDetailSerializer(serializers.ModelSerializer):
    """FULL course serializer for detail view — includes modules, lessons, enrollment status.
    
    This is the data returned when viewing a SINGLE course page.
    Includes everything needed to render the full course detail view.
    """
    tags = serializers.StringRelatedField(many=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    # Nested modules with their lessons
    modules = ModuleSerializer(many=True, read_only=True)

    # Dynamic fields computed per-user
    is_enrolled = serializers.SerializerMethodField()    # Is the current user enrolled?
    user_progress = serializers.SerializerMethodField()  # What % has the user completed?

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'short_description', 'description', 'thumbnail',
            'category_name', 'tags', 'difficulty', 'access_level',
            'estimated_hours', 'enrollment_count',
            'modules', 'is_enrolled', 'user_progress', 'created_at',
        ]

    def get_is_enrolled(self, obj):
        """Check if the current user is enrolled in this course."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return Enrollment.objects.filter(user=request.user, course=obj).exists()

    def get_user_progress(self, obj):
        """Get the user's completion progress (0-100%) for this course."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        enrollment = Enrollment.objects.filter(user=request.user, course=obj).first()
        return enrollment.progress if enrollment else 0


class EnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for course enrollments."""
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_slug = serializers.CharField(source='course.slug', read_only=True)

    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'course_title', 'course_slug', 'progress', 'completed_at', 'created_at']


class RoadmapStepSerializer(serializers.ModelSerializer):
    """Serializer for individual roadmap steps."""
    # Show linked course title (if a course is linked to this step)
    linked_course_slug = serializers.CharField(source='linked_course.slug', read_only=True, default=None)

    class Meta:
        model = RoadmapStep
        fields = [
            'id', 'title', 'description', 'order', 'week_number',
            'linked_course_slug', 'resources',
        ]


class RoadmapListSerializer(serializers.ModelSerializer):
    """Lightweight roadmap serializer for list views."""
    step_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Roadmap
        fields = [
            'id', 'title', 'slug', 'description', 'difficulty',
            'estimated_weeks', 'step_count',
        ]


class RoadmapDetailSerializer(serializers.ModelSerializer):
    """Full roadmap serializer with nested steps."""
    steps = RoadmapStepSerializer(many=True, read_only=True)

    class Meta:
        model = Roadmap
        fields = [
            'id', 'title', 'slug', 'description', 'difficulty',
            'estimated_weeks', 'steps',
        ]
