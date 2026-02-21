"""
Users Service - URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'skills', views.UserSkillViewSet, basename='user-skills')

urlpatterns = [
    path('profile/', views.ProfileView.as_view(), name='user-profile'),
    path('dashboard/', views.DashboardView.as_view(), name='user-dashboard'),
    path('activity/', views.UserActivityView.as_view(), name='user-activity'),
    path('', include(router.urls)),
]
