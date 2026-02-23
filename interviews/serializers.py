"""
Interviews Service - Serializers

Serializers for mentors, slots, bookings, and feedback.
"""

from rest_framework import serializers
from .models import Mentor, InterviewSlot, Booking, InterviewFeedback


class MentorSerializer(serializers.ModelSerializer):
    """Serializer for mentor profiles.
    
    Includes nested user fields (username, email) from the User model
    via source='user.<field>'.
    """
    # Pull fields from the related User model
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Mentor
        fields = [
            'id', 'username', 'email', 'title', 'company',
            'years_experience', 'bio', 'specializations',
            'rating', 'total_sessions', 'is_available', 'hourly_rate',
        ]


class InterviewSlotSerializer(serializers.ModelSerializer):
    """Serializer for available interview time slots.
    
    Includes the mentor's name for display in the slot listing.
    """
    mentor_name = serializers.CharField(source='mentor.user.username', read_only=True)
    # source='mentor.user.username' → follow: slot.mentor → mentor.user → user.username

    class Meta:
        model = InterviewSlot
        fields = ['id', 'mentor', 'mentor_name', 'date', 'start_time', 'end_time', 'is_booked']


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for viewing booking details (read operations)."""
    slot = InterviewSlotSerializer(read_only=True)  # Show full slot details
    # has_feedback → does this booking have feedback attached?
    has_feedback = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id', 'slot', 'status', 'interview_type',
            'notes', 'meeting_link', 'has_feedback', 'created_at',
        ]

    def get_has_feedback(self, obj):
        """Check if feedback exists for this booking.
        
        hasattr() checks if the booking has a 'feedback' attribute
        (which exists because InterviewFeedback has OneToOneField to Booking).
        """
        return hasattr(obj, 'feedback') and obj.feedback is not None


class BookingCreateSerializer(serializers.Serializer):
    """Serializer for CREATING a booking.
    
    Separate from BookingSerializer because creation needs
    different fields (slot_id) than reading (full slot object).
    
    Validation ensures the slot exists, is available, and not already booked.
    """
    slot_id = serializers.UUIDField()                 # Which time slot to book
    interview_type = serializers.ChoiceField(
        choices=Booking.INTERVIEW_TYPE_CHOICES         # Must be a valid type
    )
    notes = serializers.CharField(required=False, allow_blank=True)  # Optional notes

    def validate_slot_id(self, value):
        """Validate that the slot exists and is available for booking."""
        try:
            slot = InterviewSlot.objects.get(id=value)
        except InterviewSlot.DoesNotExist:
            raise serializers.ValidationError('Interview slot not found.')

        if slot.is_booked:
            raise serializers.ValidationError('This slot is already booked.')

        return value  # Return the validated UUID


class InterviewFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for interview feedback (read and write)."""

    class Meta:
        model = InterviewFeedback
        fields = [
            'id', 'booking', 'overall_rating', 'communication_score',
            'problem_solving_score', 'code_quality_score',
            'strengths', 'improvements', 'additional_notes',
            'recommendation', 'created_at',
        ]
