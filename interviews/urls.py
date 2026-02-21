"""
Interviews Service - URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'mentors', views.MentorViewSet, basename='mentors')

urlpatterns = [
    path('slots/', views.AvailableSlotsView.as_view(), name='interview-slots'),
    path('book/', views.BookInterviewView.as_view(), name='book-interview'),
    path('my-bookings/', views.MyBookingsView.as_view(), name='my-bookings'),
    path('feedback/<uuid:booking_id>/', views.SubmitFeedbackView.as_view(), name='submit-feedback'),
    path('', include(router.urls)),
]
