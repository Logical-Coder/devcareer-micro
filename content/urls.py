"""
Content Service - URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tags', views.TagViewSet, basename='tags')
router.register(r'categories', views.CategoryViewSet, basename='categories')
router.register(r'courses', views.CourseViewSet, basename='courses')
router.register(r'roadmaps', views.RoadmapViewSet, basename='roadmaps')

urlpatterns = [
    path('lessons/<uuid:lesson_id>/complete/', views.LessonCompleteView.as_view(), name='lesson-complete'),
    path('', include(router.urls)),
]
