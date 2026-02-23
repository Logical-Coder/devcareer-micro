"""
Practice Service - Serializers

Serializers for questions, tests, attempts, and submissions.

KEY DESIGN DECISIONS:
  1. MCQOptionSerializer hides 'is_correct' (security — prevents cheating)
  2. MCQOptionWithAnswerSerializer shows 'is_correct' (only after submission)
  3. Separate List vs Detail serializers for performance
  4. QuestionSubmitSerializer is a plain Serializer (not ModelSerializer)
     because submission involves business logic, not just saving a model
"""

from rest_framework import serializers
from .models import (
    Question, MCQOption, TestCase, Test,
    TestAttempt, QuestionAttempt,
)


class MCQOptionSerializer(serializers.ModelSerializer):
    """MCQ option WITHOUT the correct answer — sent to clients BEFORE submission.
    
    SECURITY: 'is_correct' is intentionally EXCLUDED from fields.
    If we exposed it, users could inspect the API response to find answers!
    """

    class Meta:
        model = MCQOption
        fields = ['id', 'text', 'order']
        # Note: 'is_correct' is NOT in fields → hidden from client


class MCQOptionWithAnswerSerializer(serializers.ModelSerializer):
    """MCQ option WITH the correct answer — only sent AFTER the user submits.
    
    Used in the submission response to show which answer was correct.
    """

    class Meta:
        model = MCQOption
        fields = ['id', 'text', 'is_correct', 'order']  # ← includes is_correct


class TestCaseSerializer(serializers.ModelSerializer):
    """Serializer for coding problem test cases (input/output pairs)."""

    class Meta:
        model = TestCase
        fields = ['id', 'input_data', 'expected_output', 'order']


class QuestionListSerializer(serializers.ModelSerializer):
    """Lightweight question serializer for browse/list views.
    
    Excludes the full description and answer options to keep
    list responses fast and bandwidth-efficient.
    """
    # StringRelatedField shows tag names as strings: ["Python", "DSA"]
    tags = serializers.StringRelatedField(many=True)

    class Meta:
        model = Question
        fields = [
            'id', 'title', 'slug', 'question_type', 'difficulty',
            'tags', 'company_tags', 'points', 'total_attempts',
            'success_rate', 'time_limit_seconds',
        ]


class QuestionDetailSerializer(serializers.ModelSerializer):
    """Full question serializer — includes options and sample test cases.
    
    Used when viewing a SINGLE question (solving it).
    MCQ options are included but WITHOUT is_correct (security).
    Only SAMPLE test cases are shown (hidden ones are for evaluation only).
    """
    tags = serializers.StringRelatedField(many=True)

    # Nested MCQ options (without correct answers)
    options = MCQOptionSerializer(many=True, read_only=True)

    # Only sample test cases (not hidden ones) — computed via method
    sample_test_cases = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = [
            'id', 'title', 'slug', 'question_type', 'difficulty',
            'description', 'hints', 'tags', 'company_tags',
            'points', 'time_limit_seconds', 'options', 'sample_test_cases',
            'total_attempts', 'success_rate',
        ]

    def get_sample_test_cases(self, obj):
        """Return only test cases marked as 'sample' (visible to the user).
        
        Hidden test cases (is_sample=False) are NOT shown to prevent
        users from hardcoding solutions to pass specific test cases.
        """
        cases = obj.test_cases.filter(is_sample=True)  # SQL: WHERE is_sample = TRUE
        return TestCaseSerializer(cases, many=True).data


class QuestionSubmitSerializer(serializers.Serializer):
    """Validates a question submission.
    
    This is a PLAIN Serializer (not ModelSerializer) because:
    1. Different question types submit different fields
    2. No direct model mapping needed
    3. Business logic (scoring) happens in the view
    
    For MCQ: send selected_option_id
    For Coding: send code_answer + language
    For Short Answer: send text_answer
    """
    selected_option_id = serializers.UUIDField(required=False)        # MCQ answer
    text_answer = serializers.CharField(required=False, allow_blank=True)  # Short answer
    code_answer = serializers.CharField(required=False, allow_blank=True)  # Coding solution
    language = serializers.CharField(required=False, allow_blank=True)      # Programming language
    time_taken_seconds = serializers.IntegerField(default=0)               # Time spent on question


class TestListSerializer(serializers.ModelSerializer):
    """Lightweight test serializer for list views."""
    # question_count is annotated in the view's queryset (Count('questions'))
    question_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'slug', 'description', 'test_type',
            'duration_minutes', 'total_marks', 'passing_marks',
            'question_count', 'start_time', 'end_time',
        ]


class TestDetailSerializer(serializers.ModelSerializer):
    """Full test serializer with nested questions."""
    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'slug', 'description', 'test_type',
            'duration_minutes', 'total_marks', 'passing_marks',
            'questions', 'start_time', 'end_time',
        ]


class QuestionAttemptSerializer(serializers.ModelSerializer):
    """Serializer for individual question answers within a test attempt."""
    # source='question.title' follows the FK to get the question title
    question_title = serializers.CharField(source='question.title', read_only=True)

    class Meta:
        model = QuestionAttempt
        fields = [
            'id', 'question', 'question_title', 'selected_option',
            'text_answer', 'code_answer', 'language',
            'is_correct', 'points_earned', 'time_taken_seconds',
        ]


class TestAttemptSerializer(serializers.ModelSerializer):
    """Summary serializer for a test attempt (without individual answers)."""
    test_title = serializers.CharField(source='test.title', read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'test', 'test_title', 'status', 'score',
            'total_marks', 'percentage', 'time_taken_seconds',
            'started_at', 'submitted_at',
        ]


class TestAttemptDetailSerializer(serializers.ModelSerializer):
    """Detailed test attempt serializer — includes all individual answers.
    
    Used for viewing test results after submission.
    """
    answers = QuestionAttemptSerializer(many=True, read_only=True)  # Nested answers
    test_title = serializers.CharField(source='test.title', read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'test', 'test_title', 'status', 'score',
            'total_marks', 'percentage', 'time_taken_seconds',
            'started_at', 'submitted_at', 'answers',
        ]
