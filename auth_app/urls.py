"""
Auth Service - URLs

Maps URL patterns to authentication views.
All URLs are prefixed with /api/v1/auth/ (set in config/urls.py).

ENDPOINTS:
  POST /api/v1/auth/register/         → Create new account
  POST /api/v1/auth/login/            → Login and get tokens
  POST /api/v1/auth/logout/           → Invalidate refresh token
  POST /api/v1/auth/refresh/          → Get new access token
  POST /api/v1/auth/change-password/  → Update password
"""

from django.urls import path  # path() creates URL routes
from . import views             # Import views from this app

urlpatterns = [
    # Register a new user → returns user data + JWT tokens
    path('register/', views.RegisterView.as_view(), name='auth-register'),

    # Login with email + password → returns JWT tokens
    path('login/', views.LoginView.as_view(), name='auth-login'),

    # Logout → blacklists the refresh token
    path('logout/', views.LogoutView.as_view(), name='auth-logout'),

    # Get new access token using refresh token
    # (access tokens expire every 30 minutes)
    path('refresh/', views.TokenRefreshCustomView.as_view(), name='auth-refresh'),

    # Change password (requires old password + new password)
    path('change-password/', views.ChangePasswordView.as_view(), name='auth-change-password'),
]
