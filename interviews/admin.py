from django.contrib import admin
from .models import Mentor, InterviewSlot, Booking, InterviewFeedback


@admin.register(Mentor)
class MentorAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'company', 'rating', 'total_sessions', 'is_available']
    list_filter = ['is_available', 'company']


@admin.register(InterviewSlot)
class InterviewSlotAdmin(admin.ModelAdmin):
    list_display = ['mentor', 'date', 'start_time', 'end_time', 'is_booked']
    list_filter = ['is_booked', 'date']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'slot', 'interview_type', 'status', 'created_at']
    list_filter = ['status', 'interview_type']


@admin.register(InterviewFeedback)
class InterviewFeedbackAdmin(admin.ModelAdmin):
    list_display = ['booking', 'overall_rating', 'created_at']
