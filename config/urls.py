"""
DevElevate - Root URL Configuration (API Gateway)

This file serves as the CENTRAL ROUTER for the entire application.
Every HTTP request first comes here, and Django matches the URL pattern
to decide which app should handle it.

URL STRUCTURE:
  /admin/                  → Django Admin Panel
  /api/v1/auth/           → Authentication (login, register, logout)
  /api/v1/users/          → User profiles and dashboard
  /api/v1/content/        → Courses, roadmaps, lessons
  /api/v1/practice/       → Questions, tests, submissions
  /api/v1/interviews/     → Mentors, slots, bookings
  /api/v1/payments/       → Plans, subscriptions, transactions
  /api/v1/analytics/      → Leaderboard, streaks, performance

WHY /api/v1/ prefix?
  - API versioning! If we need breaking changes, we create /api/v2/
  - Old mobile apps can still use /api/v1/ while new ones use /api/v2/
  - This is a REST API best practice used by companies like GitHub, Stripe, Twitter
"""

from django.contrib import admin                         # Django's built-in admin module
from django.urls import path, include                    # path() creates URL routes, include() delegates to app URLs
from django.conf import settings                         # Access to settings (DEBUG, MEDIA_URL, etc.)
from django.conf.urls.static import static               # Helper to serve media files during development

# urlpatterns is the master list of URL patterns
# Django checks each pattern IN ORDER until it finds a match
urlpatterns = [
    # ─── Admin Panel ─────────────────────────────────────
    # Maps /admin/ to Django's built-in admin interface
    # admin.site.urls returns all the admin URL patterns
    # Access at: http://localhost:8000/admin/
    # Login with createsuperuser credentials
    path('admin/', admin.site.urls),

    # ─── API v1 Service Routes ───────────────────────────
    # Each path() delegates to the app's own urls.py file
    # include('auth_app.urls') → loads auth_app/urls.py
    # All URLs in auth_app/urls.py are PREFIXED with 'api/v1/auth/'
    # So auth_app's 'register/' becomes '/api/v1/auth/register/'

    path('api/v1/auth/', include('auth_app.urls')),          # Login, Register, Logout, Token Refresh
    path('api/v1/users/', include('users.urls')),            # Profile, Dashboard, Skills, Activity
    path('api/v1/content/', include('content.urls')),        # Courses, Roadmaps, Lessons, Categories
    path('api/v1/practice/', include('practice.urls')),      # Questions, Tests, Submissions
    path('api/v1/interviews/', include('interviews.urls')),  # Mentors, Slots, Bookings, Feedback
    path('api/v1/payments/', include('payments.urls')),      # Plans, Subscribe, Transactions
    path('api/v1/analytics/', include('analytics.urls')),    # Leaderboard, Streaks, Performance
]

# Serve media files (user uploads like avatars, thumbnails) ONLY in development
# In production, a web server like Nginx handles this (much faster)
# settings.DEBUG is True only in development (development.py)
if settings.DEBUG:
    # static() returns URL patterns that serve files from MEDIA_ROOT
    # MEDIA_URL = 'media/' → serves at http://localhost:8000/media/
    # MEDIA_ROOT = the filesystem path where uploaded files are stored
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
