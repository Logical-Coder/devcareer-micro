"""
Payments Service - Serializers
"""
from rest_framework import serializers
from .models import Plan, Subscription, Transaction, Invoice


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ['id', 'name', 'slug', 'description', 'price', 'duration', 'features', 'is_active']


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = ['id', 'plan', 'status', 'start_date', 'end_date', 'auto_renew']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            'id', 'amount', 'currency', 'status',
            'payment_gateway', 'gateway_order_id',
            'created_at',
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    transaction = TransactionSerializer(read_only=True)

    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'billing_name', 'billing_email',
            'tax_amount', 'total_amount', 'pdf_url', 'transaction',
            'created_at',
        ]


class SubscribeSerializer(serializers.Serializer):
    plan_id = serializers.UUIDField()
