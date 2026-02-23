"""
Users Service - URLs

Maps URL patterns to view functions/classes.
These URLs are prefixed with /api/v1/users/ (set in config/urls.py).

DRF ROUTERS:
  DefaultRouter automatically generates URL patterns for ViewSets:
    GET    /skills/        → list
    POST   /skills/        → create
    GET    /skills/:id/    → retrieve
    PUT    /skills/:id/    → update
    DELETE /skills/:id/    → destroy
"""

from django.urls import path, include  # path() creates routes, include() includes router URLs
from rest_framework.routers import DefaultRouter  # Auto-generates CRUD URLs for ViewSets
from . import views  # Import views from the current app (users/views.py)

# ── Router Setup ──
# DefaultRouter creates URL patterns for ModelViewSet classes
# register(prefix, viewset, basename)
#   prefix = URL prefix (e.g., 'skills' → /api/v1/users/skills/)
#   viewset = the ViewSet class to handle requests
#   basename = used for naming the URL patterns (for reverse() lookups)
router = DefaultRouter()
router.register(r'skills', views.UserSkillViewSet, basename='skills')

# ── URL Patterns ──
urlpatterns = [
    # Profile endpoint — /api/v1/users/profile/
    # Handles GET (read profile) and PUT (update profile)
    path('profile/', views.ProfileView.as_view(), name='user-profile'),

    # Dashboard endpoint — /api/v1/users/dashboard/
    # Returns aggregated data (profile + stats + recent activity)
    path('dashboard/', views.DashboardView.as_view(), name='user-dashboard'),

    # Activity log endpoint — /api/v1/users/activity/
    # Lists recent user activities (paginated)
    path('activity/', views.UserActivityView.as_view(), name='user-activity'),

    # Include router-generated URLs
    # This adds: /api/v1/users/skills/, /api/v1/users/skills/<id>/
    path('', include(router.urls)),
]
