"""
Practice Service - Scoring Engine
Evaluates answers and updates user stats.
"""
from django.utils import timezone
from .models import Question, MCQOption, QuestionAttempt, TestAttempt


class ScoringEngine:
    """Evaluates question and test submissions."""

    @staticmethod
    def evaluate_mcq(question, selected_option_id):
        """Evaluate an MCQ answer."""
        try:
            option = MCQOption.objects.get(id=selected_option_id, question=question)
            is_correct = option.is_correct
            points = question.points if is_correct else 0
            return is_correct, points
        except MCQOption.DoesNotExist:
            return False, 0

    @staticmethod
    def evaluate_test_attempt(test_attempt):
        """Calculate total score for a test attempt."""
        answers = test_attempt.answers.all()
        total_score = sum(a.points_earned for a in answers)
        total_marks = sum(a.question.points for a in answers.select_related('question'))

        test_attempt.score = total_score
        test_attempt.total_marks = total_marks
        test_attempt.percentage = (total_score / total_marks * 100) if total_marks > 0 else 0
        test_attempt.status = 'evaluated'
        test_attempt.submitted_at = timezone.now()
        test_attempt.save()

        return test_attempt

    @staticmethod
    def update_question_stats(question):
        """Update question's attempt count and success rate."""
        total = QuestionAttempt.objects.filter(question=question).count()
        correct = QuestionAttempt.objects.filter(question=question, is_correct=True).count()

        question.total_attempts = total
        question.success_rate = (correct / total * 100) if total > 0 else 0
        question.save(update_fields=['total_attempts', 'success_rate'])