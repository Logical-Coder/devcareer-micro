"""
Content Service - Models
Courses, Modules, Lessons, Roadmaps, and Tags for learning content.
"""
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel, SoftDeleteModel


class Tag(TimeStampedModel):
    """Tags for categorizing content."""
    name = models.CharField(max_length=50, unique=True, db_index=True)
    slug = models.SlugField(unique=True)
    color = models.CharField(max_length=7, default='#3B82F6')  # Hex color

    class Meta:
        db_table = 'tags'
        ordering = ['name']

    def __str__(self):
        return self.name


class Category(TimeStampedModel):
    """Top-level categories for courses."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)  # Icon name (e.g., 'code', 'database')
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'categories'
        ordering = ['order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Course(SoftDeleteModel):
    """A course containing multiple modules."""

    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    LEVEL_CHOICES = [
        ('free', 'Free'),
        ('premium', 'Premium'),
    ]

    title = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300)
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='courses')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='authored_courses')
    tags = models.ManyToManyField(Tag, blank=True, related_name='courses')
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    access_level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='free')
    estimated_hours = models.FloatField(default=0)
    enrollment_count = models.IntegerField(default=0)
    rating = models.FloatField(default=0)
    is_published = models.BooleanField(default=False, db_index=True)

    class Meta:
        db_table = 'courses'
        indexes = [
            models.Index(fields=['category', 'difficulty']),
            models.Index(fields=['-enrollment_count']),
            models.Index(fields=['-rating']),
        ]

    def __str__(self):
        return self.title


class Module(TimeStampedModel):
    """A module (section) within a course."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'modules'
        ordering = ['order']
        unique_together = ['course', 'order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Lesson(TimeStampedModel):
    """Individual lesson within a module."""

    CONTENT_TYPE_CHOICES = [
        ('video', 'Video'),
        ('article', 'Article'),
        ('quiz', 'Quiz'),
        ('exercise', 'Exercise'),
    ]

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE_CHOICES, default='article')
    content = models.TextField(blank=True)  # Markdown content
    video_url = models.URLField(blank=True)
    duration_minutes = models.IntegerField(default=0)
    order = models.IntegerField(default=0)
    is_free_preview = models.BooleanField(default=False)

    class Meta:
        db_table = 'lessons'
        ordering = ['order']

    def __str__(self):
        return self.title


class Enrollment(TimeStampedModel):
    """Tracks which users are enrolled in which courses."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    progress_percent = models.FloatField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'enrollments'
        unique_together = ['user', 'course']

    def __str__(self):
        return f"{self.user.username} → {self.course.title}"


class LessonProgress(TimeStampedModel):
    """Tracks lesson completion per user."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'lesson_progress'
        unique_together = ['user', 'lesson']


class Roadmap(SoftDeleteModel):
    """Structured learning roadmap (e.g., 'Full Stack Developer', 'DSA Mastery')."""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='roadmaps/thumbnails/', blank=True, null=True)
    difficulty = models.CharField(max_length=15, choices=Course.DIFFICULTY_CHOICES, default='beginner')
    estimated_weeks = models.IntegerField(default=4)
    is_published = models.BooleanField(default=False)

    class Meta:
        db_table = 'roadmaps'

    def __str__(self):
        return self.title


class RoadmapStep(TimeStampedModel):
    """Individual step in a roadmap."""
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name='steps')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name='roadmap_steps')
    external_url = models.URLField(blank=True)
    order = models.IntegerField(default=0)
    week_number = models.IntegerField(default=1)

    class Meta:
        db_table = 'roadmap_steps'
        ordering = ['week_number', 'order']

    def __str__(self):
        return f"{self.roadmap.title} - Step {self.order}: {self.title}"
