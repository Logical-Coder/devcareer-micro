"""
Content Service - Views
Courses, Roadmaps, Enrollments, and Progress tracking.
"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Count, Prefetch
from django.utils import timezone

from core.permissions import IsAdminOrReadOnly
from .models import (
    Tag, Category, Course, Module, Lesson,
    Enrollment, LessonProgress, Roadmap,
)
from .serializers import (
    TagSerializer, CategorySerializer,
    CourseListSerializer, CourseDetailSerializer,
    EnrollmentSerializer, RoadmapListSerializer,
    RoadmapDetailSerializer, LessonSerializer,
)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.annotate(course_count=Count('courses'))
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """Public course listing and detail views."""
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filterset_fields = ['category__slug', 'difficulty', 'access_level']
    search_fields = ['title', 'description', 'tags__name']
    ordering_fields = ['enrollment_count', 'rating', 'created_at']

    def get_queryset(self):
        queryset = (
            Course.objects
            .filter(is_published=True, is_active=True)
            .select_related('category', 'author')
            .prefetch_related('tags')
        )
        if self.action == 'list':
            queryset = queryset.annotate(module_count=Count('modules'))
        else:
            queryset = queryset.prefetch_related(
                Prefetch('modules', queryset=Module.objects.prefetch_related('lessons'))
            )
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CourseDetailSerializer
        return CourseListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def enroll(self, request, slug=None):
        """Enroll the authenticated user in a course."""
        course = self.get_object()

        if course.access_level == 'premium':
            if not hasattr(request.user, 'profile') or not request.user.profile.is_premium:
                return Response(
                    {'error': 'This course requires a premium subscription.'},
                    status=status.HTTP_403_FORBIDDEN,
                )

        enrollment, created = Enrollment.objects.get_or_create(
            user=request.user, course=course,
        )

        if not created:
            return Response({'message': 'Already enrolled.'})

        course.enrollment_count += 1
        course.save(update_fields=['enrollment_count'])

        return Response(
            {'message': 'Enrolled successfully.'},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_courses(self, request):
        """List courses the user is enrolled in."""
        enrollments = (
            Enrollment.objects
            .filter(user=request.user)
            .select_related('course', 'course__category')
            .order_by('-created_at')
        )
        serializer = EnrollmentSerializer(enrollments, many=True)
        return Response(serializer.data)


class LessonCompleteView(generics.GenericAPIView):
    """Mark a lesson as completed."""
    permission_classes = [IsAuthenticated]

    def post(self, request, lesson_id):
        try:
            lesson = Lesson.objects.select_related('module__course').get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response(
                {'error': 'Lesson not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        progress, created = LessonProgress.objects.get_or_create(
            user=request.user, lesson=lesson,
            defaults={'is_completed': True, 'completed_at': timezone.now()},
        )
        if not created and not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            progress.save()

        # Update enrollment progress
        course = lesson.module.course
        total_lessons = Lesson.objects.filter(module__course=course).count()
        completed_lessons = LessonProgress.objects.filter(
            user=request.user,
            lesson__module__course=course,
            is_completed=True,
        ).count()

        if total_lessons > 0:
            enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
            if enrollment:
                enrollment.progress_percent = (completed_lessons / total_lessons) * 100
                if enrollment.progress_percent >= 100:
                    enrollment.completed_at = timezone.now()
                enrollment.save()

        return Response({
            'message': 'Lesson marked as complete.',
            'progress': f'{completed_lessons}/{total_lessons}',
        })


class RoadmapViewSet(viewsets.ReadOnlyModelViewSet):
    """Public roadmap listing and detail."""
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        queryset = Roadmap.objects.filter(is_published=True, is_active=True)
        if self.action == 'list':
            queryset = queryset.annotate(step_count=Count('steps'))
        else:
            queryset = queryset.prefetch_related('steps', 'steps__course')
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RoadmapDetailSerializer
        return RoadmapListSerializer
