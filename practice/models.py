"""
Practice Service - Models

The practice engine handles coding interview preparation:
  - Questions (MCQ, Coding, System Design, Short Answer)
  - MCQ Options (answer choices for MCQ questions)
  - Test Cases (input/output for coding problems)
  - Tests (timed assessments with multiple questions)
  - Test Attempts (user's attempt at a test)
  - Question Attempts (individual answers)

MODEL RELATIONSHIPS:
  Question ──1:N──→ MCQOption    (MCQ has 4 options)
  Question ──1:N──→ TestCase     (coding problem has test cases)
  Test     ──M:N──→ Question     (test has multiple questions)
  User     ──1:N──→ TestAttempt  (user takes multiple tests)
  TestAttempt ──1:N──→ QuestionAttempt (attempt has answers to multiple questions)
"""

from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Question(TimeStampedModel):
    """A practice question (MCQ, Coding, System Design).
    
    Questions are the core of the practice engine.
    They have different types, each with different UI and evaluation logic.
    """

    TYPE_CHOICES = [
        ('mcq', 'Multiple Choice'),       # Choose one correct answer from options
        ('coding', 'Coding Problem'),      # Write code, evaluated against test cases
        ('system_design', 'System Design'),# Open-ended design question
        ('short_answer', 'Short Answer'),  # Free-text answer
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),       # 10 points
        ('medium', 'Medium'),   # 20 points
        ('hard', 'Hard'),       # 30 points
    ]

    # ── Question Content ──
    title = models.CharField(max_length=300, db_index=True)     # Question title (indexed for search)
    slug = models.SlugField(unique=True)                         # URL-safe identifier
    question_type = models.CharField(max_length=15, choices=TYPE_CHOICES, db_index=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, db_index=True)
    description = models.TextField()   # Full question text (Markdown supported)
    hints = models.TextField(blank=True)        # Optional hints shown to struggling users
    explanation = models.TextField(blank=True)   # Explanation shown AFTER answer submission

    # ── Author & Tags ──
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_questions')
    tags = models.ManyToManyField('content.Tag', blank=True, related_name='questions')

    # Company tags — which companies ask this question in interviews
    # JSONField stores a list directly: ['Google', 'Amazon', 'Meta']
    # Stored as JSON because company names are free-form, not a separate model
    company_tags = models.JSONField(default=list, blank=True)

    # ── Scoring ──
    points = models.IntegerField(default=10)             # Points earned for correct answer
    time_limit_seconds = models.IntegerField(default=300) # Time limit (300s = 5 minutes)

    # ── Publishing & Stats ──
    is_published = models.BooleanField(default=False, db_index=True)  # Only visible when published
    total_attempts = models.IntegerField(default=0)      # Cached — how many times attempted
    success_rate = models.FloatField(default=0)           # Cached — percentage of correct answers

    class Meta:
        db_table = 'questions'
        indexes = [
            # Composite index for filtering: "Find all easy MCQs"
            models.Index(fields=['question_type', 'difficulty']),
            # Index for popularity sorting: "Most attempted questions"
            models.Index(fields=['-total_attempts']),
        ]

    def __str__(self):
        return f"[{self.difficulty}] {self.title}"


class MCQOption(TimeStampedModel):
    """One answer option for an MCQ question.
    
    Each MCQ has typically 4 options, with exactly 1 marked as correct.
    
    SECURITY: The 'is_correct' field is NOT sent to the client
    (MCQOptionSerializer excludes it). It's only shown AFTER submission
    (MCQOptionWithAnswerSerializer includes it).
    """
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    # CASCADE = if question is deleted, delete all its options too
    text = models.TextField()                    # Option text (e.g., "O(log n)")
    is_correct = models.BooleanField(default=False)  # Is this the correct answer?
    order = models.IntegerField(default=0)       # Display order (0=A, 1=B, 2=C, 3=D)

    class Meta:
        db_table = 'mcq_options'
        ordering = ['order']  # Options always displayed in order


class TestCase(TimeStampedModel):
    """Test case for a coding problem.
    
    Coding questions have INPUT → expected OUTPUT pairs.
    The user's code is run against these test cases to check correctness.
    
    SAMPLE vs HIDDEN test cases:
      is_sample=True  → shown to the user (for debugging)
      is_sample=False → hidden (only used for final evaluation)
    """
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField()       # Input fed to the user's code
    expected_output = models.TextField()   # Expected output to compare against
    is_sample = models.BooleanField(default=True)  # Visible to the user?
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'test_cases'
        ordering = ['order']


class Test(TimeStampedModel):
    """A timed test consisting of multiple questions.
    
    Tests bundle questions together for structured assessment:
      - Practice test: self-study, no time pressure
      - Mock interview: simulates real interview conditions
      - Company specific: questions from a specific company
      - Weekly challenge: community-wide competition
    """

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

    # ManyToManyField — a test has multiple questions, a question can be in multiple tests
    questions = models.ManyToManyField(Question, related_name='tests', blank=True)

    duration_minutes = models.IntegerField(default=30)    # Time limit for the entire test
    total_marks = models.IntegerField(default=100)        # Maximum possible score
    passing_marks = models.IntegerField(default=60)       # Minimum score to pass
    is_published = models.BooleanField(default=False)

    # For scheduled tests (weekly challenges with start/end times)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'tests'

    def __str__(self):
        return self.title


class TestAttempt(TimeStampedModel):
    """A user's attempt at taking a test.
    
    Tracks the overall progress and result of a test session.
    
    STATUS FLOW:
      in_progress → submitted → evaluated
      in_progress → timed_out (if time expires)
    """

    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),  # User is currently taking the test
        ('submitted', 'Submitted'),       # User clicked submit
        ('timed_out', 'Timed Out'),       # Timer expired
        ('evaluated', 'Evaluated'),       # Answers have been scored
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='test_attempts')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='in_progress')

    # ── Scoring ──
    score = models.FloatField(default=0)           # Points earned
    total_marks = models.IntegerField(default=0)    # Maximum possible points
    percentage = models.FloatField(default=0)       # (score / total_marks) * 100
    time_taken_seconds = models.IntegerField(default=0)  # How long the user took

    # ── Timestamps ──
    started_at = models.DateTimeField(auto_now_add=True)   # When the test was started
    submitted_at = models.DateTimeField(null=True, blank=True)  # When the test was submitted

    class Meta:
        db_table = 'test_attempts'
        indexes = [
            # Fast lookup: "Find all attempts by user X for test Y"
            models.Index(fields=['user', 'test']),
            # Leaderboard: "Top scores for user X across all tests"
            models.Index(fields=['user', '-score']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.test.title} ({self.status})"


class QuestionAttempt(TimeStampedModel):
    """Individual question answer within a test or standalone practice.
    
    Records exactly what the user answered and whether it was correct.
    Can be linked to a TestAttempt (part of a test) or standalone (practice mode).
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='question_attempts')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='attempts')

    # Optional: link to test attempt (null if standalone practice)
    test_attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, null=True, blank=True, related_name='answers')

    # ── Answer Data (depends on question type) ──
    selected_option = models.ForeignKey(MCQOption, on_delete=models.SET_NULL, null=True, blank=True)  # For MCQ
    text_answer = models.TextField(blank=True)    # For short answer / system design
    code_answer = models.TextField(blank=True)    # For coding problems
    language = models.CharField(max_length=20, blank=True)  # Programming language: python, javascript, etc.

    # ── Evaluation ──
    is_correct = models.BooleanField(null=True)   # Null = not yet evaluated
    points_earned = models.IntegerField(default=0)
    time_taken_seconds = models.IntegerField(default=0)

    class Meta:
        db_table = 'question_attempts'
        indexes = [
            models.Index(fields=['user', 'question']),  # Fast lookup for user's attempt history
        ]

    def __str__(self):
        return f"{self.user.username} → {self.question.title}"
