"""
Practice Service - Views
Questions, Tests, Submissions, and Results.
"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Count
from django.utils import timezone

from .models import (
    Question, Test, TestAttempt, QuestionAttempt,
)
from .serializers import (
    QuestionListSerializer, QuestionDetailSerializer,
    QuestionSubmitSerializer, TestListSerializer,
    TestDetailSerializer, TestAttemptSerializer,
    TestAttemptDetailSerializer,
)
from .services import ScoringEngine


class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse and solve practice questions."""
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filterset_fields = ['question_type', 'difficulty']
    search_fields = ['title', 'description', 'company_tags']
    ordering_fields = ['difficulty', 'total_attempts', 'success_rate', 'created_at']

    def get_queryset(self):
        return (
            Question.objects
            .filter(is_published=True)
            .prefetch_related('tags', 'options')
            .order_by('-created_at')
        )

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return QuestionDetailSerializer
        return QuestionListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def submit(self, request, slug=None):
        """Submit an answer to a question."""
        question = self.get_object()
        serializer = QuestionSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        is_correct = None
        points_earned = 0

        # Evaluate MCQ
        if question.question_type == 'mcq' and data.get('selected_option_id'):
            is_correct, points_earned = ScoringEngine.evaluate_mcq(
                question, data['selected_option_id']
            )

        # Save attempt
        attempt = QuestionAttempt.objects.create(
            user=request.user,
            question=question,
            selected_option_id=data.get('selected_option_id'),
            text_answer=data.get('text_answer', ''),
            code_answer=data.get('code_answer', ''),
            language=data.get('language', ''),
            is_correct=is_correct,
            points_earned=points_earned,
            time_taken_seconds=data.get('time_taken_seconds', 0),
        )

        # Update stats
        ScoringEngine.update_question_stats(question)

        # Update user points
        if points_earned > 0 and hasattr(request.user, 'profile'):
            request.user.profile.total_points += points_earned
            request.user.profile.save(update_fields=['total_points'])

        return Response({
            'is_correct': is_correct,
            'points_earned': points_earned,
            'explanation': question.explanation,
            'correct_answer': self._get_correct_answer(question),
        })

    def _get_correct_answer(self, question):
        if question.question_type == 'mcq':
            correct = question.options.filter(is_correct=True).first()
            return {'option_id': str(correct.id), 'text': correct.text} if correct else None
        return None


class TestViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse and take tests."""
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filterset_fields = ['test_type']

    def get_queryset(self):
        queryset = Test.objects.filter(is_published=True)
        if self.action == 'list':
            queryset = queryset.annotate(question_count=Count('questions'))
        else:
            queryset = queryset.prefetch_related('questions', 'questions__tags')
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TestDetailSerializer
        return TestListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def start(self, request, slug=None):
        """Start a test attempt."""
        test = self.get_object()

        # Check for existing in-progress attempt
        existing = TestAttempt.objects.filter(
            user=request.user, test=test, status='in_progress'
        ).first()

        if existing:
            return Response(TestAttemptSerializer(existing).data)

        attempt = TestAttempt.objects.create(
            user=request.user,
            test=test,
            total_marks=test.total_marks,
        )

        return Response(
            TestAttemptSerializer(attempt).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated],
            url_path='submit/(?P<attempt_id>[^/.]+)')
    def submit_test(self, request, slug=None, attempt_id=None):
        """Submit all answers for a test attempt."""
        try:
            attempt = TestAttempt.objects.get(
                id=attempt_id, user=request.user, status='in_progress'
            )
        except TestAttempt.DoesNotExist:
            return Response(
                {'error': 'Test attempt not found or already submitted.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Calculate time taken
        attempt.time_taken_seconds = int(
            (timezone.now() - attempt.started_at).total_seconds()
        )

        # Evaluate
        ScoringEngine.evaluate_test_attempt(attempt)

        return Response(TestAttemptDetailSerializer(attempt).data)


class TestAttemptHistoryView(generics.ListAPIView):
    """View test attempt history for the authenticated user."""
    serializer_class = TestAttemptSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            TestAttempt.objects
            .filter(user=self.request.user)
            .select_related('test')
            .order_by('-created_at')
        )


class TestAttemptResultView(generics.RetrieveAPIView):
    """View detailed result of a test attempt."""
    serializer_class = TestAttemptDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            TestAttempt.objects
            .filter(user=self.request.user)
            .select_related('test')
            .prefetch_related('answers', 'answers__question')
        )
