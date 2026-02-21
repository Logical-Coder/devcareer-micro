"""
Interviews Service - Views
"""
from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db import transaction

from core.permissions import IsMentor
from .models import Mentor, InterviewSlot, Booking, InterviewFeedback
from .serializers import (
    MentorSerializer, InterviewSlotSerializer,
    BookingSerializer, BookingCreateSerializer,
    InterviewFeedbackSerializer,
)


class MentorViewSet(viewsets.ReadOnlyModelViewSet):
    """Browse available mentors."""
    queryset = Mentor.objects.filter(is_available=True).select_related('user')
    serializer_class = MentorSerializer
    permission_classes = [AllowAny]
    search_fields = ['user__username', 'company', 'specializations']


class AvailableSlotsView(generics.ListAPIView):
    """List available (unbooked) interview slots."""
    serializer_class = InterviewSlotSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            InterviewSlot.objects
            .filter(is_booked=False)
            .select_related('mentor__user')
            .order_by('date', 'start_time')
        )
        mentor_id = self.request.query_params.get('mentor')
        if mentor_id:
            queryset = queryset.filter(mentor_id=mentor_id)
        date = self.request.query_params.get('date')
        if date:
            queryset = queryset.filter(date=date)
        return queryset


class BookInterviewView(generics.CreateAPIView):
    """Book a mock interview slot."""
    serializer_class = BookingCreateSerializer
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            slot = InterviewSlot.objects.select_for_update().get(
                id=serializer.validated_data['slot_id'],
                is_booked=False,
            )
        except InterviewSlot.DoesNotExist:
            return Response(
                {'error': 'Slot not available.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        booking = Booking.objects.create(
            user=request.user,
            slot=slot,
            interview_type=serializer.validated_data['interview_type'],
            notes=serializer.validated_data.get('notes', ''),
        )

        slot.is_booked = True
        slot.save(update_fields=['is_booked'])

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class MyBookingsView(generics.ListAPIView):
    """List authenticated user's bookings."""
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Booking.objects
            .filter(user=self.request.user)
            .select_related('slot', 'slot__mentor__user')
            .prefetch_related('feedback')
            .order_by('-created_at')
        )


class SubmitFeedbackView(generics.CreateAPIView):
    """Mentor submits feedback for a completed interview."""
    serializer_class = InterviewFeedbackSerializer
    permission_classes = [IsAuthenticated, IsMentor]

    def create(self, request, booking_id, *args, **kwargs):
        try:
            booking = Booking.objects.get(
                id=booking_id,
                slot__mentor__user=request.user,
                status='confirmed',
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found or not your session.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(booking=booking)

        booking.status = 'completed'
        booking.save(update_fields=['status'])

        return Response(serializer.data, status=status.HTTP_201_CREATED)
