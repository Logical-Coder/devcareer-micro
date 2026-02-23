"""
Content Service - Views

Handles all content-related API endpoints:
  - Tags & Categories (public, read-only)
  - Courses (browse, view details, enroll, track progress)
  - Roadmaps (browse, view details)
  - Lesson completion

VIEW TYPES:
  ReadOnlyModelViewSet → only GET (list + retrieve), no create/update/delete
  APIView → full manual control for custom actions
"""

from rest_framework import viewsets, status           # ViewSet classes and HTTP status codes
from rest_framework.decorators import action           # Custom actions on ViewSets
from rest_framework.response import Response           # JSON response
from rest_framework.views import APIView               # Base API view
from rest_framework.permissions import IsAuthenticated, AllowAny  # Permission classes
from django.db.models import Count                     # SQL COUNT aggregation
from django.utils import timezone                      # Current datetime (timezone-aware)

from .models import (
    Tag, Category, Course, Module, Lesson,
    Enrollment, LessonProgress, Roadmap,
)
from .serializers import (
    TagSerializer, CategorySerializer,
    CourseListSerializer, CourseDetailSerializer,
    RoadmapListSerializer, RoadmapDetailSerializer,
)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve tags (public, read-only).
    
    Endpoints:
      GET /api/v1/content/tags/          → list all tags
      GET /api/v1/content/tags/<slug>/   → get a specific tag
    
    ReadOnlyModelViewSet provides only list() and retrieve() actions.
    """
    queryset = Tag.objects.all()                  # Return all tags
    serializer_class = TagSerializer              # Use TagSerializer
    permission_classes = [AllowAny]               # Public — no authentication needed
    pagination_class = None                       # No pagination (tags are a small set)
    lookup_field = 'slug'                         # Use slug instead of ID in URLs


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve categories with course counts.
    
    Endpoints:
      GET /api/v1/content/categories/          → list categories with course_count
      GET /api/v1/content/categories/<slug>/   → get a specific category
    """
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None
    lookup_field = 'slug'

    def get_queryset(self):
        """Annotate each category with the number of published courses.
        
        annotate() adds a COMPUTED COLUMN to the queryset.
        Count('courses', filter=...) counts only published courses.
        
        SQL equivalent:
          SELECT categories.*, COUNT(courses.id) AS course_count
          FROM categories LEFT JOIN courses ON ...
          WHERE courses.is_published = TRUE
          GROUP BY categories.id
        """
        return Category.objects.filter(is_active=True).annotate(
            course_count=Count('courses', filter=models.Q(courses__is_published=True))
        )


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse courses, view details, enroll, and list enrolled courses.
    
    Endpoints:
      GET  /api/v1/content/courses/                → list all published courses
      GET  /api/v1/content/courses/<slug>/          → course detail with modules/lessons
      POST /api/v1/content/courses/<slug>/enroll/   → enroll in a course
      GET  /api/v1/content/courses/my_courses/      → list courses user is enrolled in
    
    Uses different serializers for list vs detail (performance optimization).
    """
    permission_classes = [AllowAny]            # Public browsing
    lookup_field = 'slug'                      # Use slug in URLs instead of UUID
    filterset_fields = ['difficulty', 'access_level', 'category__slug']  # Filter: ?difficulty=easy
    search_fields = ['title', 'description']    # Search: ?search=python
    ordering_fields = ['created_at', 'enrollment_count', 'title']  # Order: ?ordering=-enrollment_count

    def get_queryset(self):
        """Return published courses with optimized queries.
        
        select_related('category', 'author'):
          Performs SQL JOIN to fetch related objects in ONE query.
          Without it: N+1 problem (1 query per course for each FK).
        
        prefetch_related('tags'):
          Fetches all tags in a SEPARATE batch query (more efficient for M2M).
          Instead of N queries, it uses 2 queries total.
        """
        queryset = (
            Course.objects
            .filter(is_published=True, is_active=True)  # Only published, non-deleted courses
            .select_related('category', 'author')        # Eager load FK relationships
            .prefetch_related('tags')                     # Eager load M2M relationships
        )

        # For detail view, also prefetch modules and their lessons
        if self.action == 'retrieve':
            queryset = queryset.prefetch_related(
                'modules',                    # Prefetch modules
                'modules__lessons',           # Prefetch lessons within modules
            )

        return queryset

    def get_serializer_class(self):
        """Use different serializers based on the action.
        
        List uses CourseListSerializer (lightweight — no modules/lessons).
        Detail uses CourseDetailSerializer (full — includes everything).
        """
        if self.action == 'retrieve':
            return CourseDetailSerializer
        return CourseListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def enroll(self, request, slug=None):
        """Enroll the authenticated user in this course.
        
        @action(detail=True) → operates on a SINGLE course (requires slug in URL)
        URL: POST /api/v1/content/courses/<slug>/enroll/
        
        get_or_create() → either creates a new enrollment or returns the existing one.
        This prevents duplicate enrollments.
        Returns a tuple: (enrollment_object, was_created_boolean)
        """
        course = self.get_object()  # Get the course by slug (handles 404 automatically)

        # get_or_create returns (object, created_boolean)
        # If enrollment already exists → created=False, returns existing enrollment
        # If new → created=True, creates and returns new enrollment
        enrollment, created = Enrollment.objects.get_or_create(
            user=request.user,
            course=course,
        )

        if created:
            # Increment the course's enrollment counter (denormalized)
            # F('enrollment_count') + 1 → SQL: UPDATE courses SET enrollment_count = enrollment_count + 1
            # This avoids race conditions (two users enrolling simultaneously)
            from django.db.models import F
            Course.objects.filter(id=course.id).update(enrollment_count=F('enrollment_count') + 1)

        return Response({
            'message': 'Enrolled successfully' if created else 'Already enrolled',
            'enrollment_id': str(enrollment.id),
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_courses(self, request):
        """List courses the user is enrolled in.
        
        @action(detail=False) → operates on the COLLECTION (no specific course)
        URL: GET /api/v1/content/courses/my_courses/
        """
        enrollments = Enrollment.objects.filter(
            user=request.user
        ).select_related('course', 'course__category')

        # Build response with enrollment data + course info
        data = [
            {
                'enrollment_id': str(e.id),
                'course': CourseListSerializer(e.course, context={'request': request}).data,
                'progress': e.progress,
                'enrolled_at': e.created_at,
                'completed_at': e.completed_at,
            }
            for e in enrollments
        ]

        return Response(data)


class LessonCompleteView(APIView):
    """Mark a lesson as completed for the authenticated user.
    
    POST /api/v1/content/lessons/<uuid:lesson_id>/complete/
    
    Also updates the overall course progress percentage.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, lesson_id):
        """Handle marking a lesson as complete."""
        try:
            lesson = Lesson.objects.select_related('module__course').get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({'error': 'Lesson not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Create completion record (or get existing — handles double-clicks)
        progress, created = LessonProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
        )

        if created:
            # Update course progress
            course = lesson.module.course  # Navigate: lesson → module → course

            # Count total lessons in this course
            total_lessons = Lesson.objects.filter(module__course=course).count()

            # Count how many lessons the user has completed in this course
            completed_lessons = LessonProgress.objects.filter(
                user=request.user,
                lesson__module__course=course,  # Filter through relationships
            ).count()

            # Calculate progress percentage
            progress_pct = (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0

            # Update the enrollment record with new progress
            Enrollment.objects.filter(
                user=request.user,
                course=course,
            ).update(
                progress=progress_pct,
                # Mark as completed if all lessons are done
                completed_at=timezone.now() if progress_pct >= 100 else None,
            )

        return Response({
            'message': 'Lesson completed' if created else 'Already completed',
            'lesson_id': str(lesson_id),
        })


class RoadmapViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse roadmaps and view details with steps.
    
    Endpoints:
      GET /api/v1/content/roadmaps/          → list all published roadmaps
      GET /api/v1/content/roadmaps/<slug>/   → roadmap detail with steps
    """
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        queryset = Roadmap.objects.filter(is_published=True, is_active=True)
        if self.action == 'list':
            # Annotate with step count for list view
            queryset = queryset.annotate(step_count=Count('steps'))
        else:
            # Prefetch steps for detail view
            queryset = queryset.prefetch_related('steps')
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RoadmapDetailSerializer
        return RoadmapListSerializer
