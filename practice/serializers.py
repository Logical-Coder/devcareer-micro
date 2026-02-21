"""
Practice Service - Serializers
"""
from rest_framework import serializers
from .models import (
    Question, MCQOption, TestCase, Test,
    TestAttempt, QuestionAttempt,
)


class MCQOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MCQOption
        fields = ['id', 'text', 'order']
        # Note: is_correct is NOT exposed to the client


class MCQOptionWithAnswerSerializer(serializers.ModelSerializer):
    """Shows correct answer - only after submission."""
    class Meta:
        model = MCQOption
        fields = ['id', 'text', 'is_correct', 'order']


class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ['id', 'input_data', 'expected_output', 'order']


class QuestionListSerializer(serializers.ModelSerializer):
    """Lightweight question for lists."""
    tags = serializers.StringRelatedField(many=True)

    class Meta:
        model = Question
        fields = [
            'id', 'title', 'slug', 'question_type', 'difficulty',
            'tags', 'company_tags', 'points', 'total_attempts',
            'success_rate', 'time_limit_seconds',
        ]


class QuestionDetailSerializer(serializers.ModelSerializer):
    """Full question with options/test cases."""
    tags = serializers.StringRelatedField(many=True)
    options = MCQOptionSerializer(many=True, read_only=True)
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
        """Only show sample test cases, not hidden ones."""
        cases = obj.test_cases.filter(is_sample=True)
        return TestCaseSerializer(cases, many=True).data


class QuestionSubmitSerializer(serializers.Serializer):
    """Submit an answer to a question."""
    selected_option_id = serializers.UUIDField(required=False)
    text_answer = serializers.CharField(required=False, allow_blank=True)
    code_answer = serializers.CharField(required=False, allow_blank=True)
    language = serializers.CharField(required=False, allow_blank=True)
    time_taken_seconds = serializers.IntegerField(default=0)


class TestListSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'slug', 'description', 'test_type',
            'duration_minutes', 'total_marks', 'passing_marks',
            'question_count', 'start_time', 'end_time',
        ]


class TestDetailSerializer(serializers.ModelSerializer):
    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'slug', 'description', 'test_type',
            'duration_minutes', 'total_marks', 'passing_marks',
            'questions', 'start_time', 'end_time',
        ]


class QuestionAttemptSerializer(serializers.ModelSerializer):
    question_title = serializers.CharField(source='question.title', read_only=True)

    class Meta:
        model = QuestionAttempt
        fields = [
            'id', 'question', 'question_title', 'selected_option',
            'text_answer', 'code_answer', 'language',
            'is_correct', 'points_earned', 'time_taken_seconds',
        ]


class TestAttemptSerializer(serializers.ModelSerializer):
    test_title = serializers.CharField(source='test.title', read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'test', 'test_title', 'status', 'score',
            'total_marks', 'percentage', 'time_taken_seconds',
            'started_at', 'submitted_at',
        ]


class TestAttemptDetailSerializer(serializers.ModelSerializer):
    answers = QuestionAttemptSerializer(many=True, read_only=True)
    test_title = serializers.CharField(source='test.title', read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'test', 'test_title', 'status', 'score',
            'total_marks', 'percentage', 'time_taken_seconds',
            'started_at', 'submitted_at', 'answers',
        ]
