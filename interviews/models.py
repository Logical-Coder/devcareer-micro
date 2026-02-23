"""
Interviews Service - Models

Mock interview booking system connecting users with mentors.

FLOW:
  1. Mentor creates available time slots (InterviewSlot)
  2. User browses available slots and books one (Booking)
  3. Interview happens (video call, etc.)
  4. Mentor submits structured feedback (InterviewFeedback)

MODEL RELATIONSHIPS:
  Mentor ←──1:1──→ User         (mentor is a user with extra profile)
  Mentor ──1:N──→ InterviewSlot (mentor has many available slots)
  User ──→ Booking ←── InterviewSlot (booking links user to a slot)
  Booking ──1:1──→ InterviewFeedback (feedback for a completed interview)
"""

from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Mentor(TimeStampedModel):
    """Mentor profile for conducting mock interviews.
    
    Mentors are experienced developers who offer mock interviews.
    Created by linking a regular User account to a Mentor profile.
    
    Accessed via: user.mentor_profile (OneToOneField related_name)
    Checked by: IsMentor permission class (in core/permissions.py)
    """
    # OneToOneField = each user can have AT MOST one mentor profile
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mentor_profile')

    title = models.CharField(max_length=100)        # e.g., "Senior SDE @ Google"
    company = models.CharField(max_length=100)       # Company name (for credibility)
    years_experience = models.IntegerField(default=0) # Years in industry
    bio = models.TextField(blank=True)               # About the mentor

    # Specializations stored as JSON list: ['DSA', 'System Design', 'React']
    specializations = models.JSONField(default=list, blank=True)

    # ── Stats (denormalized for performance) ──
    rating = models.FloatField(default=5.0)          # Average rating (1.0 to 5.0)
    total_sessions = models.IntegerField(default=0)  # Number of completed sessions

    # ── Availability ──
    is_available = models.BooleanField(default=True)  # Currently accepting bookings?
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    # DecimalField for money — NOT FloatField!
    # FloatField has precision issues: 0.1 + 0.2 = 0.30000000000000004
    # DecimalField stores exact values: 0.1 + 0.2 = 0.30

    class Meta:
        db_table = 'mentors'

    def __str__(self):
        return f"{self.user.username} ({self.title})"


class InterviewSlot(TimeStampedModel):
    """A time slot when a mentor is available for interviews.
    
    Mentors create slots → users browse and book available slots.
    Once booked, is_booked=True and other users can't book it.
    """
    mentor = models.ForeignKey(Mentor, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField(db_index=True)             # Date of the slot
    start_time = models.TimeField()                     # Start time
    end_time = models.TimeField()                       # End time
    is_booked = models.BooleanField(default=False)      # True when someone books this slot

    class Meta:
        db_table = 'interview_slots'
        ordering = ['date', 'start_time']  # Sort by date then time

    def __str__(self):
        return f"{self.mentor.user.username} - {self.date} {self.start_time}-{self.end_time}"


class Booking(TimeStampedModel):
    """A booking linking a user to a mentor's interview slot.
    
    STATUS FLOW:
      confirmed → completed (interview happened)
      confirmed → cancelled (user or mentor cancelled)
      confirmed → no_show (user didn't attend)
    """

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    slot = models.OneToOneField(InterviewSlot, on_delete=models.CASCADE, related_name='booking')
    # OneToOneField on slot — each slot can only have ONE booking
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='confirmed')
    notes = models.TextField(blank=True)  # User's notes (topics they want to focus on)

    # Interview type (behavioral, technical, system design)
    INTERVIEW_TYPE_CHOICES = [
        ('technical', 'Technical/DSA'),
        ('system_design', 'System Design'),
        ('behavioral', 'Behavioral'),
        ('full_mock', 'Full Mock'),
    ]
    interview_type = models.CharField(max_length=15, choices=INTERVIEW_TYPE_CHOICES, default='technical')

    # Optional meeting link (video call URL)
    meeting_link = models.URLField(blank=True)

    class Meta:
        db_table = 'bookings'

    def __str__(self):
        return f"{self.user.username} → {self.slot}"


class InterviewFeedback(TimeStampedModel):
    """Structured feedback from the mentor after an interview.
    
    Provides detailed scoring across multiple dimensions
    (communication, problem-solving, code quality, etc.)
    """
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='feedback')
    # OneToOneField — one feedback per booking

    # ── Scores (1-10 scale) ──
    overall_rating = models.IntegerField()          # Overall performance
    communication_score = models.IntegerField()     # How well they communicated
    problem_solving_score = models.IntegerField()   # Approach to problem-solving
    code_quality_score = models.IntegerField()      # Code structure and quality

    # ── Written Feedback ──
    strengths = models.TextField()                  # What the user did well
    improvements = models.TextField()               # Areas to improve
    additional_notes = models.TextField(blank=True) # Additional comments

    # ── Recommendation ──
    RECOMMENDATION_CHOICES = [
        ('strong_hire', 'Strong Hire'),
        ('hire', 'Hire'),
        ('no_hire', 'No Hire'),
        ('strong_no_hire', 'Strong No Hire'),
    ]
    recommendation = models.CharField(max_length=15, choices=RECOMMENDATION_CHOICES)

    class Meta:
        db_table = 'interview_feedback'

    def __str__(self):
        return f"Feedback for {self.booking}"
