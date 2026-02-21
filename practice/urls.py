"""
Practice Service - URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'questions', views.QuestionViewSet, basename='questions')
router.register(r'tests', views.TestViewSet, basename='tests')

urlpatterns = [
    path('attempts/', views.TestAttemptHistoryView.as_view(), name='test-attempts'),
    path('attempts/<uuid:pk>/', views.TestAttemptResultView.as_view(), name='test-attempt-result'),
    path('', include(router.urls)),
]
