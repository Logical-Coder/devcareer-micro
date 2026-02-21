"""
Interviews Service - Models
Mock interview slots, bookings, mentors, and feedback.
"""
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Mentor(TimeStampedModel):
    """Mentor profile for conducting mock interviews."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mentor_profile')
    title = models.CharField(max_length=100)  # e.g., "Senior SDE @ Google"
    company = models.CharField(max_length=100)
    years_experience = models.IntegerField(default=0)
    bio = models.TextField()
    specializations = models.JSONField(default=list)  # ['DSA', 'System Design', 'Frontend']
    rating = models.FloatField(default=5.0)
    total_sessions = models.IntegerField(default=0)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = 'mentors'

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class InterviewSlot(TimeStampedModel):
    """Available time slots for mock interviews."""
    mentor = models.ForeignKey(Mentor, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField(db_index=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        db_table = 'interview_slots'
        ordering = ['date', 'start_time']
        unique_together = ['mentor', 'date', 'start_time']

    def __str__(self):
        return f"{self.mentor.user.username} - {self.date} {self.start_time}"


class Booking(TimeStampedModel):
    """A booked interview session."""

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]

    INTERVIEW_TYPE_CHOICES = [
        ('dsa', 'DSA / Coding'),
        ('system_design', 'System Design'),
        ('behavioral', 'Behavioral'),
        ('frontend', 'Frontend'),
        ('backend', 'Backend'),
        ('fullstack', 'Full Stack'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    slot = models.OneToOneField(InterviewSlot, on_delete=models.CASCADE, related_name='booking')
    interview_type = models.CharField(max_length=20, choices=INTERVIEW_TYPE_CHOICES)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='confirmed')
    notes = models.TextField(blank=True)
    meeting_link = models.URLField(blank=True)

    class Meta:
        db_table = 'bookings'

    def __str__(self):
        return f"{self.user.username} with {self.slot.mentor.user.username}"


class InterviewFeedback(TimeStampedModel):
    """Feedback from mentor after a mock interview."""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='feedback')
    overall_rating = models.IntegerField()  # 1-10
    communication_score = models.IntegerField(default=5)
    problem_solving_score = models.IntegerField(default=5)
    coding_score = models.IntegerField(default=5)
    strengths = models.TextField(blank=True)
    improvements = models.TextField(blank=True)
    detailed_feedback = models.TextField(blank=True)
    recommended_topics = models.JSONField(default=list)

    class Meta:
        db_table = 'interview_feedback'

    def __str__(self):
        return f"Feedback for {self.booking}"
