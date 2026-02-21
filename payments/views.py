"""
Payments Service - Views
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from datetime import timedelta

from .models import Plan, Subscription, Transaction
from .serializers import (
    PlanSerializer, SubscriptionSerializer,
    TransactionSerializer, SubscribeSerializer,
)


class PlanListView(generics.ListAPIView):
    """List all active subscription plans."""
    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class SubscribeView(APIView):
    """Create a new subscription."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SubscribeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            plan = Plan.objects.get(id=serializer.validated_data['plan_id'], is_active=True)
        except Plan.DoesNotExist:
            return Response(
                {'error': 'Plan not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check for existing active subscription
        active_sub = Subscription.objects.filter(
            user=request.user, status='active',
        ).first()
        if active_sub:
            return Response(
                {'error': 'You already have an active subscription.', 'subscription': SubscriptionSerializer(active_sub).data},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Calculate end date
        duration_map = {
            'monthly': timedelta(days=30),
            'quarterly': timedelta(days=90),
            'yearly': timedelta(days=365),
        }
        end_date = timezone.now() + duration_map.get(plan.duration, timedelta(days=30))

        # Create subscription
        subscription = Subscription.objects.create(
            user=request.user,
            plan=plan,
            end_date=end_date,
        )

        # Create transaction (pending payment)
        transaction = Transaction.objects.create(
            user=request.user,
            subscription=subscription,
            amount=plan.price,
            status='pending',
        )

        # Update user premium status
        if hasattr(request.user, 'profile'):
            request.user.profile.is_premium = True
            request.user.profile.save(update_fields=['is_premium'])

        return Response({
            'message': 'Subscription created.',
            'subscription': SubscriptionSerializer(subscription).data,
            'transaction_id': str(transaction.id),
        }, status=status.HTTP_201_CREATED)


class MySubscriptionView(generics.RetrieveAPIView):
    """Get current active subscription."""
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return Subscription.objects.filter(
            user=self.request.user, status='active'
        ).select_related('plan').first()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if not instance:
            return Response({'message': 'No active subscription.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(self.get_serializer(instance).data)


class TransactionHistoryView(generics.ListAPIView):
    """List user's transaction history."""
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-created_at')


class PaymentWebhookView(APIView):
    """Handle payment gateway webhooks (Razorpay)."""
    permission_classes = [AllowAny]

    def post(self, request):
        # TODO: Verify webhook signature
        # TODO: Update transaction status
        # TODO: Activate/deactivate subscription
        # This is a placeholder for Razorpay webhook integration
        return Response({'status': 'received'})
