"""
Practice Service - Views

Handles practice questions, tests, submissions, and results.

ENDPOINTS:
  GET  /api/v1/practice/questions/              → browse questions
  GET  /api/v1/practice/questions/<slug>/        → question detail
  POST /api/v1/practice/questions/<slug>/submit/ → submit answer
  GET  /api/v1/practice/tests/                   → browse tests
  GET  /api/v1/practice/tests/<slug>/            → test detail
  POST /api/v1/practice/tests/<slug>/start/      → start a test attempt
  POST /api/v1/practice/tests/<slug>/submit/<id> → submit test answers
  GET  /api/v1/practice/attempts/                → test attempt history
  GET  /api/v1/practice/attempts/<id>/           → detailed test result
"""

from rest_framework import viewsets, generics, status  # DRF view classes and HTTP status codes
from rest_framework.decorators import action            # Custom ViewSet actions
from rest_framework.response import Response            # JSON response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Count                      # SQL COUNT aggregation
from django.utils import timezone                        # Timezone-aware datetime

from .models import (
    Question, Test, TestAttempt, QuestionAttempt,
)
from .serializers import (
    QuestionListSerializer, QuestionDetailSerializer,
    QuestionSubmitSerializer, TestListSerializer,
    TestDetailSerializer, TestAttemptSerializer,
    TestAttemptDetailSerializer,
)
from .services import ScoringEngine  # Business logic for evaluating answers


class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse and solve practice questions.
    
    ReadOnlyModelViewSet provides list() and retrieve() only.
    The submit() action is added via @action decorator.
    """
    permission_classes = [AllowAny]                # Public browsing (no auth needed)
    lookup_field = 'slug'                           # Use slug in URLs
    filterset_fields = ['question_type', 'difficulty']  # Filter: ?question_type=mcq&difficulty=easy
    search_fields = ['title', 'description', 'company_tags']  # Search: ?search=binary
    ordering_fields = ['difficulty', 'total_attempts', 'success_rate', 'created_at']

    def get_queryset(self):
        """Return published questions with prefetched related data."""
        return (
            Question.objects
            .filter(is_published=True)                   # Only published questions
            .prefetch_related('tags', 'options')         # Eager load tags and MCQ options
            .order_by('-created_at')                     # Newest first
        )

    def get_serializer_class(self):
        """List view gets lightweight serializer, detail view gets full serializer."""
        if self.action == 'retrieve':
            return QuestionDetailSerializer
        return QuestionListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def submit(self, request, slug=None):
        """Submit an answer to a question.
        
        @action(detail=True) → URL includes the question slug
        POST /api/v1/practice/questions/<slug>/submit/
        
        FLOW:
          1. Validate the submission data
          2. Evaluate the answer (MCQ → check is_correct)
          3. Record the attempt in the database
          4. Update question statistics (total_attempts, success_rate)
          5. Award points to the user
          6. Return result with explanation
        """
        question = self.get_object()  # Get the question by slug

        # 1. Validate submission data
        serializer = QuestionSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        is_correct = None      # Will be set by evaluation
        points_earned = 0      # Will be set by evaluation

        # 2. Evaluate MCQ answer
        if question.question_type == 'mcq' and data.get('selected_option_id'):
            # ScoringEngine checks if the selected option is correct
            is_correct, points_earned = ScoringEngine.evaluate_mcq(
                question, data['selected_option_id']
            )

        # 3. Save the attempt to the database
        attempt = QuestionAttempt.objects.create(
            user=request.user,
            question=question,
            selected_option_id=data.get('selected_option_id'),  # MCQ answer
            text_answer=data.get('text_answer', ''),             # Short answer
            code_answer=data.get('code_answer', ''),             # Coding answer
            language=data.get('language', ''),                    # Programming language
            is_correct=is_correct,
            points_earned=points_earned,
            time_taken_seconds=data.get('time_taken_seconds', 0),
        )

        # 4. Update question statistics (total attempts, success rate)
        ScoringEngine.update_question_stats(question)

        # 5. Award points to the user's profile
        if points_earned > 0 and hasattr(request.user, 'profile'):
            request.user.profile.total_points += points_earned
            # update_fields → only update total_points column (faster than full save)
            request.user.profile.save(update_fields=['total_points'])

        # 6. Return the result
        return Response({
            'is_correct': is_correct,
            'points_earned': points_earned,
            'explanation': question.explanation,         # Show explanation after submission
            'correct_answer': self._get_correct_answer(question),  # Show correct answer
        })

    def _get_correct_answer(self, question):
        """Get the correct answer for display after submission.
        
        Private method (prefixed with _) — not called by DRF, only by submit().
        For MCQ: returns the correct option's ID and text.
        """
        if question.question_type == 'mcq':
            correct = question.options.filter(is_correct=True).first()
            return {'option_id': str(correct.id), 'text': correct.text} if correct else None
        return None


class TestViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse and take tests.
    
    List view shows test overview with question count.
    Detail view shows full test with all questions.
    """
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filterset_fields = ['test_type']  # Filter by test type: ?test_type=mock

    def get_queryset(self):
        queryset = Test.objects.filter(is_published=True)
        if self.action == 'list':
            # For list: annotate with question count (SQL COUNT)
            # This adds a 'question_count' attribute to each test
            queryset = queryset.annotate(question_count=Count('questions'))
        else:
            # For detail: prefetch all questions and their tags
            queryset = queryset.prefetch_related('questions', 'questions__tags')
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TestDetailSerializer
        return TestListSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def start(self, request, slug=None):
        """Start a new test attempt (or resume an existing one).
        
        POST /api/v1/practice/tests/<slug>/start/
        
        IDEMPOTENT: If the user already has an in-progress attempt,
        return that instead of creating a duplicate.
        """
        test = self.get_object()

        # Check for existing in-progress attempt
        # This prevents starting multiple attempts for the same test
        existing = TestAttempt.objects.filter(
            user=request.user, test=test, status='in_progress'
        ).first()

        if existing:
            # Return the existing attempt (resume)
            return Response(TestAttemptSerializer(existing).data)

        # Create a new attempt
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
        """Submit all answers for a test attempt.
        
        POST /api/v1/practice/tests/<slug>/submit/<attempt_id>
        
        url_path='submit/(?P<attempt_id>[^/.]+)' → regex extracts attempt_id from URL
        The regex [^/.]+ matches any characters except / and . (captures the UUID)
        """
        try:
            # Find the attempt — must belong to this user and be in-progress
            attempt = TestAttempt.objects.get(
                id=attempt_id, user=request.user, status='in_progress'
            )
        except TestAttempt.DoesNotExist:
            return Response(
                {'error': 'Test attempt not found or already submitted.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Calculate how long the user took
        attempt.time_taken_seconds = int(
            (timezone.now() - attempt.started_at).total_seconds()
        )

        # Evaluate all answers and calculate the final score
        ScoringEngine.evaluate_test_attempt(attempt)

        # Return the detailed result with all answers
        return Response(TestAttemptDetailSerializer(attempt).data)


class TestAttemptHistoryView(generics.ListAPIView):
    """View test attempt history for the authenticated user.
    
    GET /api/v1/practice/attempts/
    Returns a list of all past test attempts (newest first).
    """
    serializer_class = TestAttemptSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            TestAttempt.objects
            .filter(user=self.request.user)    # Only this user's attempts
            .select_related('test')             # Eager load test data (avoid N+1)
            .order_by('-created_at')            # Newest first
        )


class TestAttemptResultView(generics.RetrieveAPIView):
    """View detailed result of a single test attempt.
    
    GET /api/v1/practice/attempts/<uuid>/
    Shows score, percentage, and all individual answers.
    """
    serializer_class = TestAttemptDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            TestAttempt.objects
            .filter(user=self.request.user)
            .select_related('test')
            .prefetch_related('answers', 'answers__question')  # Eager load answers + questions
        )
