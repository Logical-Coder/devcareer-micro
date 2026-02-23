"""
Practice Service - Scoring Engine

Business logic for evaluating answers and calculating scores.
Separated from views to follow the Single Responsibility Principle (SRP).

This class contains PURE BUSINESS LOGIC — no HTTP request/response handling.
Views call these methods to evaluate submissions.

DESIGN PATTERN: Service Layer
  View → receives HTTP request, validates data
  Service → contains business logic (scoring, evaluation)
  Model → data persistence
"""

from django.utils import timezone
from .models import Question, MCQOption, QuestionAttempt, TestAttempt


class ScoringEngine:
    """Evaluates question and test submissions.
    
    All methods are @staticmethod (no need for self/instance).
    This makes them easy to call: ScoringEngine.evaluate_mcq(question, option_id)
    """

    @staticmethod
    def evaluate_mcq(question, selected_option_id):
        """Evaluate an MCQ answer.
        
        Args:
            question: The Question model instance
            selected_option_id: UUID of the selected MCQOption
        
        Returns:
            tuple: (is_correct: bool, points: int)
        
        LOGIC:
          1. Find the MCQ option by ID (must belong to this question)
          2. Check if it's the correct answer
          3. Award full points if correct, 0 if wrong
        """
        try:
            # Get the selected option — must belong to THIS question
            # (security check — prevents submitting an option from a different question)
            option = MCQOption.objects.get(id=selected_option_id, question=question)

            is_correct = option.is_correct           # Boolean from the database
            points = question.points if is_correct else 0  # Full points or zero

            return is_correct, points

        except MCQOption.DoesNotExist:
            # Invalid option ID — treat as wrong answer
            return False, 0

    @staticmethod
    def evaluate_test_attempt(test_attempt):
        """Calculate total score for a completed test attempt.
        
        Args:
            test_attempt: TestAttempt instance with answers
        
        Returns:
            TestAttempt: Updated attempt with score, percentage, and status
        
        SCORING:
          total_score = sum of points_earned for each answer
          total_marks = sum of each question's max points
          percentage = (total_score / total_marks) * 100
        """
        # Get all answers for this attempt
        answers = test_attempt.answers.all()

        # Sum up points earned across all answers
        total_score = sum(a.points_earned for a in answers)

        # Sum up maximum possible points (the question's point value)
        # select_related('question') avoids N+1 — fetches question data in same query
        total_marks = sum(a.question.points for a in answers.select_related('question'))

        # Update the attempt record
        test_attempt.score = total_score
        test_attempt.total_marks = total_marks
        # Calculate percentage (avoid division by zero)
        test_attempt.percentage = (total_score / total_marks * 100) if total_marks > 0 else 0
        test_attempt.status = 'evaluated'                     # Mark as scored
        test_attempt.submitted_at = timezone.now()            # Record submission time
        test_attempt.save()                                    # Persist to database

        return test_attempt

    @staticmethod
    def update_question_stats(question):
        """Update a question's attempt count and success rate.
        
        Called after EVERY submission to keep statistics current.
        These are DENORMALIZED values (cached in the question row)
        for performance — avoids counting on every list request.
        
        DENORMALIZATION:
          Instead of: SELECT COUNT(*) FROM question_attempts WHERE question_id=x (on every request)
          We store: question.total_attempts = 150, question.success_rate = 73.5
          Updated once per submission (write-time cost) instead of per-read cost.
        """
        # Count total attempts for this question
        total = QuestionAttempt.objects.filter(question=question).count()

        # Count correct attempts
        correct = QuestionAttempt.objects.filter(question=question, is_correct=True).count()

        # Update the question's cached stats
        question.total_attempts = total
        question.success_rate = (correct / total * 100) if total > 0 else 0

        # update_fields → only update these 2 columns (not the entire row)
        question.save(update_fields=['total_attempts', 'success_rate'])