"""
Payments Service - URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    path('plans/', views.PlanListView.as_view(), name='plans'),
    path('subscribe/', views.SubscribeView.as_view(), name='subscribe'),
    path('my-subscription/', views.MySubscriptionView.as_view(), name='my-subscription'),
    path('transactions/', views.TransactionHistoryView.as_view(), name='transactions'),
    path('webhook/', views.PaymentWebhookView.as_view(), name='payment-webhook'),
]
