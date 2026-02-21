"""
Content Service - Serializers
"""
from rest_framework import serializers
from .models import (
    Tag, Category, Course, Module, Lesson,
    Enrollment, LessonProgress, Roadmap, RoadmapStep,
)


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'color']


class CategorySerializer(serializers.ModelSerializer):
    course_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'order', 'course_count']


class LessonSerializer(serializers.ModelSerializer):
    is_completed = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            'id', 'title', 'content_type', 'content', 'video_url',
            'duration_minutes', 'order', 'is_free_preview', 'is_completed',
        ]

    def get_is_completed(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return LessonProgress.objects.filter(
                user=request.user, lesson=obj, is_completed=True
            ).exists()
        return False


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    lesson_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Module
        fields = ['id', 'title', 'description', 'order', 'lessons', 'lesson_count']


class CourseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for course lists."""
    category_name = serializers.CharField(source='category.name', read_only=True, default='')
    author_name = serializers.CharField(source='author.username', read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    module_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'short_description', 'thumbnail',
            'category_name', 'author_name', 'tags', 'difficulty',
            'access_level', 'estimated_hours', 'enrollment_count',
            'rating', 'module_count', 'created_at',
        ]


class CourseDetailSerializer(serializers.ModelSerializer):
    """Full course detail with modules and lessons."""
    category = CategorySerializer(read_only=True)
    author_name = serializers.CharField(source='author.username', read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    modules = ModuleSerializer(many=True, read_only=True)
    is_enrolled = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'description', 'short_description',
            'thumbnail', 'category', 'author_name', 'tags', 'difficulty',
            'access_level', 'estimated_hours', 'enrollment_count',
            'rating', 'modules', 'is_enrolled', 'progress', 'created_at',
        ]

    def get_is_enrolled(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Enrollment.objects.filter(user=request.user, course=obj).exists()
        return False

    def get_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            enrollment = Enrollment.objects.filter(user=request.user, course=obj).first()
            return enrollment.progress_percent if enrollment else 0
        return 0


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'progress_percent', 'completed_at', 'created_at']


class RoadmapStepSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title', read_only=True, default='')

    class Meta:
        model = RoadmapStep
        fields = ['id', 'title', 'description', 'course', 'course_title', 'external_url', 'order', 'week_number']


class RoadmapListSerializer(serializers.ModelSerializer):
    step_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Roadmap
        fields = ['id', 'title', 'slug', 'description', 'thumbnail', 'difficulty', 'estimated_weeks', 'step_count']


class RoadmapDetailSerializer(serializers.ModelSerializer):
    steps = RoadmapStepSerializer(many=True, read_only=True)

    class Meta:
        model = Roadmap
        fields = ['id', 'title', 'slug', 'description', 'thumbnail', 'difficulty', 'estimated_weeks', 'steps']
