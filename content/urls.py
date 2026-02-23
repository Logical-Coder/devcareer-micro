"""
Content Service - URLs

Maps URL patterns to content views.
All URLs are prefixed with /api/v1/content/ (set in config/urls.py).

ENDPOINTS:
  GET  /api/v1/content/tags/                      → list tags
  GET  /api/v1/content/categories/                → list categories
  GET  /api/v1/content/courses/                   → list courses
  GET  /api/v1/content/courses/<slug>/            → course detail
  POST /api/v1/content/courses/<slug>/enroll/     → enroll in course
  GET  /api/v1/content/courses/my_courses/        → enrolled courses
  POST /api/v1/content/lessons/<uuid>/complete/   → mark lesson complete
  GET  /api/v1/content/roadmaps/                  → list roadmaps
  GET  /api/v1/content/roadmaps/<slug>/           → roadmap detail
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# ── Router Setup ──
# DefaultRouter generates URL patterns for ViewSets
router = DefaultRouter()
router.register(r'tags', views.TagViewSet, basename='tags')            # /api/v1/content/tags/
router.register(r'categories', views.CategoryViewSet, basename='categories')  # /api/v1/content/categories/
router.register(r'courses', views.CourseViewSet, basename='courses')   # /api/v1/content/courses/
router.register(r'roadmaps', views.RoadmapViewSet, basename='roadmaps')  # /api/v1/content/roadmaps/

urlpatterns = [
    # Lesson completion — not a ViewSet, so we define it manually
    # <uuid:lesson_id> captures a UUID from the URL and passes it to the view
    path('lessons/<uuid:lesson_id>/complete/', views.LessonCompleteView.as_view(), name='lesson-complete'),

    # Include all router-generated URLs
    path('', include(router.urls)),
]
