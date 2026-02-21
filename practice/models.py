"""
Practice Service - Models
MCQs, Coding Problems, System Design Questions, Tests, and Scoring.
"""
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Question(TimeStampedModel):
    """A practice question (MCQ, Coding, System Design)."""

    TYPE_CHOICES = [
        ('mcq', 'Multiple Choice'),
        ('coding', 'Coding Problem'),
        ('system_design', 'System Design'),
        ('short_answer', 'Short Answer'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    title = models.CharField(max_length=300, db_index=True)
    slug = models.SlugField(unique=True)
    question_type = models.CharField(max_length=15, choices=TYPE_CHOICES, db_index=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, db_index=True)
    description = models.TextField()  # Markdown
    hints = models.TextField(blank=True)
    explanation = models.TextField(blank=True)  # Shown after attempt
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_questions')
    tags = models.ManyToManyField('content.Tag', blank=True, related_name='questions')
    company_tags = models.JSONField(default=list, blank=True)  # ['Google', 'Amazon', 'Meta']
    points = models.IntegerField(default=10)
    time_limit_seconds = models.IntegerField(default=300)  # 5 min default
    is_published = models.BooleanField(default=False, db_index=True)
    total_attempts = models.IntegerField(default=0)
    success_rate = models.FloatField(default=0)  # Percentage

    class Meta:
        db_table = 'questions'
        indexes = [
            models.Index(fields=['question_type', 'difficulty']),
            models.Index(fields=['-total_attempts']),
        ]

    def __str__(self):
        return f"[{self.difficulty}] {self.title}"


class MCQOption(TimeStampedModel):
    """Options for MCQ questions."""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'mcq_options'
        ordering = ['order']


class TestCase(TimeStampedModel):
    """Test cases for coding problems."""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField()
    expected_output = models.TextField()
    is_sample = models.BooleanField(default=True)  # Visible to user?
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'test_cases'
        ordering = ['order']


class Test(TimeStampedModel):
    """A timed test consisting of multiple questions."""

    TYPE_CHOICES = [
        ('practice', 'Practice'),
        ('mock', 'Mock Interview'),
        ('company', 'Company Specific'),
        ('weekly', 'Weekly Challenge'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    test_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='practice')
    questions = models.ManyToManyField(Question, related_name='tests', blank=True)
    duration_minutes = models.IntegerField(default=30)
    total_marks = models.IntegerField(default=100)
    passing_marks = models.IntegerField(default=60)
    is_published = models.BooleanField(default=False)
    start_time = models.DateTimeField(null=True, blank=True)  # For scheduled tests
    end_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'tests'

    def __str__(self):
        return self.title


class TestAttempt(TimeStampedModel):
    """A user's attempt at a test."""

    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('timed_out', 'Timed Out'),
        ('evaluated', 'Evaluated'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='test_attempts')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='in_progress')
    score = models.FloatField(default=0)
    total_marks = models.IntegerField(default=0)
    percentage = models.FloatField(default=0)
    time_taken_seconds = models.IntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'test_attempts'
        indexes = [
            models.Index(fields=['user', 'test']),
            models.Index(fields=['user', '-score']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.test.title} ({self.status})"


class QuestionAttempt(TimeStampedModel):
    """Individual question answer within a test attempt or standalone practice."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='question_attempts')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='attempts')
    test_attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, null=True, blank=True, related_name='answers')
    selected_option = models.ForeignKey(MCQOption, on_delete=models.SET_NULL, null=True, blank=True)
    text_answer = models.TextField(blank=True)
    code_answer = models.TextField(blank=True)
    language = models.CharField(max_length=20, blank=True)  # python, javascript, etc.
    is_correct = models.BooleanField(null=True)
    points_earned = models.IntegerField(default=0)
    time_taken_seconds = models.IntegerField(default=0)

    class Meta:
        db_table = 'question_attempts'
        indexes = [
            models.Index(fields=['user', 'question']),
        ]

    def __str__(self):
        return f"{self.user.username} → {self.question.title}"
