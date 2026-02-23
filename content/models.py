"""
Content Service - Models

The content service manages ALL learning content in the platform:
  - Tags & Categories (organization/taxonomy)
  - Courses → Modules → Lessons (hierarchical content structure)
  - Enrollments & Lesson Progress (user's learning journey)
  - Roadmaps → RoadmapSteps (career learning paths)

DATABASE RELATIONSHIPS:
  Category ──1:N──→ Course  (one category has many courses)
  Course ──M:N──→ Tag       (courses can have multiple tags, tags can be on multiple courses)
  Course ──1:N──→ Module    (one course has many modules)
  Module ──1:N──→ Lesson    (one module has many lessons)
  User ──→ Enrollment ←── Course  (many-to-many through Enrollment)
  User ──→ LessonProgress ←── Lesson (tracks which lessons are completed)
  Roadmap ──1:N──→ RoadmapStep
"""

from django.db import models                    # Django ORM
from django.conf import settings                # For AUTH_USER_MODEL
from core.models import TimeStampedModel, SoftDeleteModel  # Our base models


class Tag(TimeStampedModel):
    """Tags for categorizing content (e.g., Python, React, DSA).
    
    Tags are CROSS-CUTTING — they can be applied to courses, questions, etc.
    Unlike categories (hierarchical), tags are flat and flexible.
    """
    name = models.CharField(max_length=50, unique=True)   # Tag name (unique, no duplicates)
    slug = models.SlugField(unique=True)                   # URL-safe version: "system-design"
    # SlugField = CharField that only allows letters, numbers, hyphens, underscores
    # Used in URLs: /api/v1/content/tags/system-design/
    color = models.CharField(max_length=7, default='#6C63FF')  # Hex color for UI display

    class Meta:
        db_table = 'tags'         # Explicit table name
        ordering = ['name']        # Alphabetical order by default

    def __str__(self):
        return self.name


class Category(TimeStampedModel):
    """Top-level categories for organizing courses.
    
    Examples: "Data Structures & Algorithms", "Web Development", "DevOps"
    Each course belongs to ONE category (ForeignKey on Course model).
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)             # URL-safe: "data-structures"
    description = models.TextField(blank=True)        # Category description
    icon = models.CharField(max_length=50, blank=True)  # Icon name for frontend (e.g., 'code', 'globe')
    order = models.IntegerField(default=0)            # Display order in navigation
    is_active = models.BooleanField(default=True)     # Hide inactive categories

    class Meta:
        db_table = 'categories'
        ordering = ['order']              # Sort by display order
        verbose_name_plural = 'categories'  # Correct pluralization in admin

    def __str__(self):
        return self.name


class Course(SoftDeleteModel):
    """A learning course containing modules and lessons.
    
    SoftDeleteModel gives us: id, created_at, updated_at, is_active, deleted_at
    So courses are never truly deleted — just hidden.
    
    ACCESS LEVELS:
      free    → available to all users
      premium → requires active subscription (checked by IsSubscribed permission)
    """

    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    ACCESS_CHOICES = [
        ('free', 'Free'),
        ('premium', 'Premium'),
    ]

    # ── Basic Info ──
    title = models.CharField(max_length=200, db_index=True)   # Course title (indexed for search)
    slug = models.SlugField(unique=True)                       # URL-safe unique identifier
    short_description = models.CharField(max_length=300)       # One-liner for course cards
    description = models.TextField()                            # Full description (supports Markdown)
    thumbnail = models.ImageField(upload_to='courses/', blank=True)  # Course image

    # ── Classification ──
    # ForeignKey = many courses can belong to one category
    # on_delete=SET_NULL → if category is deleted, set this field to NULL (don't delete the course)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='courses')

    # ManyToManyField = courses can have multiple tags, tags can be on multiple courses
    # Creates a junction table (course_id, tag_id) automatically
    tags = models.ManyToManyField(Tag, blank=True, related_name='courses')

    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    access_level = models.CharField(max_length=10, choices=ACCESS_CHOICES, default='free')

    # ── Author ──
    # The user who created this course (usually admin)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='authored_courses')

    # ── Metadata ──
    estimated_hours = models.IntegerField(default=0)     # Estimated completion time
    enrollment_count = models.IntegerField(default=0)    # Cached count (denormalized for performance)
    is_published = models.BooleanField(default=False, db_index=True)  # Only published courses are visible

    class Meta:
        db_table = 'courses'
        indexes = [
            # Composite index for common queries:
            # "Find all published beginner courses" → WHERE is_published=True AND difficulty='beginner'
            models.Index(fields=['is_published', 'difficulty']),
        ]

    def __str__(self):
        return self.title


class Module(TimeStampedModel):
    """A section/chapter within a course.
    
    Courses are divided into modules for logical grouping:
      Course: "DSA Masterclass"
        Module 1: "Arrays & Strings"
        Module 2: "Linked Lists"
        Module 3: "Trees & Graphs"
    """
    # Which course this module belongs to (CASCADE = delete module if course is deleted)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)  # Display order within the course (0, 1, 2, ...)

    class Meta:
        db_table = 'modules'
        ordering = ['order']  # Always sorted by order

    def __str__(self):
        return f"{self.course.title} → {self.title}"


class Lesson(TimeStampedModel):
    """Individual lesson/topic within a module.
    
    Each lesson has a specific content type:
      video    → embedded video player
      article  → rich text/Markdown content
      exercise → coding exercise with tests
      quiz     → quick knowledge check
    """

    CONTENT_TYPE_CHOICES = [
        ('video', 'Video'),
        ('article', 'Article'),
        ('exercise', 'Exercise'),
        ('quiz', 'Quiz'),
    ]

    # Which module this lesson belongs to
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE_CHOICES, default='article')

    # Lesson content (Markdown or HTML)
    content = models.TextField()

    # Video URL for video lessons (YouTube, Vimeo, etc.)
    video_url = models.URLField(blank=True)

    duration_minutes = models.IntegerField(default=0)    # Estimated reading/watching time
    order = models.IntegerField(default=0)               # Display order within the module
    is_free = models.BooleanField(default=True)          # Free preview even in premium courses?

    class Meta:
        db_table = 'lessons'
        ordering = ['order']

    def __str__(self):
        return self.title


class Enrollment(TimeStampedModel):
    """Records a user's enrollment in a course.
    
    This is a THROUGH MODEL for the User↔Course many-to-many relationship.
    Instead of a simple M2M, we use a separate model to store extra data:
      - When was the user enrolled?
      - What's their completion progress?
      - When did they complete the course?
    """

    # Which user enrolled
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')

    # Which course they enrolled in
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')

    # Completion percentage (0 to 100, updated as lessons are completed)
    progress = models.FloatField(default=0)

    # When the course was fully completed (null if still in progress)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'enrollments'
        # unique_together prevents duplicate enrollments
        # One user can only enroll in a course ONCE
        unique_together = ['user', 'course']
        indexes = [
            models.Index(fields=['user', 'course']),  # Fast lookup: "Is user X enrolled in course Y?"
        ]

    def __str__(self):
        return f"{self.user.username} → {self.course.title}"


class LessonProgress(TimeStampedModel):
    """Tracks whether a user has completed a specific lesson.
    
    Used to:
      1. Show checkmarks on completed lessons in the UI
      2. Calculate course completion progress (% in Enrollment)
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed = models.BooleanField(default=True)          # True when user marks the lesson as done
    completed_at = models.DateTimeField(auto_now_add=True)  # Timestamp of completion

    class Meta:
        db_table = 'lesson_progress'
        unique_together = ['user', 'lesson']  # Can only complete once

    def __str__(self):
        return f"{self.user.username} completed {self.lesson.title}"


class Roadmap(SoftDeleteModel):
    """A structured career learning path.
    
    Roadmaps guide users through a sequence of topics/steps
    to achieve a career goal (e.g., "Full Stack Developer in 12 Weeks").
    
    Different from courses — roadmaps are higher-level guidance,
    while courses are detailed content.
    """

    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    estimated_weeks = models.IntegerField(default=4)         # How long to complete the roadmap
    is_published = models.BooleanField(default=False)

    class Meta:
        db_table = 'roadmaps'

    def __str__(self):
        return self.title


class RoadmapStep(TimeStampedModel):
    """An individual step within a roadmap.
    
    Each step represents a topic or skill to learn in a specific week.
    Steps are ordered sequentially (week 1, week 2, etc.).
    """
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name='steps')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)       # Display order
    week_number = models.IntegerField(default=1)  # Which week this step belongs to

    # Optional link to a related course (if this step has detailed content)
    linked_course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)

    # Resources — list of useful links for this step
    resources = models.JSONField(default=list, blank=True)
    # e.g., [{"title": "MDN Web Docs", "url": "https://mdn.dev", "type": "article"}]

    class Meta:
        db_table = 'roadmap_steps'
        ordering = ['order']

    def __str__(self):
        return f"{self.roadmap.title} → Step {self.order}: {self.title}"
