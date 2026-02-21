"""
Interviews Service - Serializers
"""
from rest_framework import serializers
from .models import Mentor, InterviewSlot, Booking, InterviewFeedback


class MentorSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Mentor
        fields = [
            'id', 'username', 'email', 'title', 'company',
            'years_experience', 'bio', 'specializations',
            'rating', 'total_sessions', 'hourly_rate', 'is_available',
        ]


class InterviewSlotSerializer(serializers.ModelSerializer):
    mentor_name = serializers.CharField(source='mentor.user.username', read_only=True)

    class Meta:
        model = InterviewSlot
        fields = ['id', 'mentor', 'mentor_name', 'date', 'start_time', 'end_time', 'is_booked']


class InterviewFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewFeedback
        fields = [
            'id', 'overall_rating', 'communication_score',
            'problem_solving_score', 'coding_score',
            'strengths', 'improvements', 'detailed_feedback',
            'recommended_topics', 'created_at',
        ]


class BookingSerializer(serializers.ModelSerializer):
    slot = InterviewSlotSerializer(read_only=True)
    feedback = InterviewFeedbackSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'slot', 'interview_type', 'status',
            'notes', 'meeting_link', 'feedback', 'created_at',
        ]


class BookingCreateSerializer(serializers.Serializer):
    slot_id = serializers.UUIDField()
    interview_type = serializers.ChoiceField(choices=Booking.INTERVIEW_TYPE_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
