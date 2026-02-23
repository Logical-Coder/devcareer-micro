"""
DevElevate - Base Settings
Shared across ALL environments (development + production).

This file contains settings that DON'T change between environments:
  - Installed apps, middleware, templates
  - REST framework config, JWT config
  - Celery, logging, i18n
  - Password validators

Environment-SPECIFIC settings (like DATABASE, DEBUG, CORS) are in
development.py and production.py, which IMPORT this file first.
"""

import os                        # For reading environment variables with os.environ.get()
from pathlib import Path         # Modern path handling (works on Windows, Mac, Linux)
from datetime import timedelta   # For calculating JWT token lifetimes

# ─── BASE DIRECTORY ──────────────────────────────────────────
# Build paths inside the project like this: BASE_DIR / 'subdir'
# __file__ = this file (base.py)
# .resolve() = get the absolute path
# .parent = go up one directory
# .parent.parent = settings/ → config/ → project root
# So BASE_DIR = c:\Users\mjpra\Documents\career\devcareer-micro\
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ─── SECRET KEY ──────────────────────────────────────────────
# Used for cryptographic signing (sessions, tokens, password hashing)
# SECURITY WARNING: keep the secret key used in production secret!
# In production, this MUST come from an environment variable
# os.environ.get(key, default) → reads env var, uses default if not found
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-_tsrz1n)aq^a31*z7$5^_or8th1a!ahx^mx7p9zamp4lh7tuu#'
    # ↑ This default is ONLY for development — never use in production
)

# ─── INSTALLED APPS ──────────────────────────────────────────
# Every Django app must be registered here to work
# Django loads these in order (matters for migrations and signals)
INSTALLED_APPS = [
    # ── Django Built-in Apps ──
    'django.contrib.admin',            # Admin panel at /admin/
    'django.contrib.auth',             # User authentication system (login, permissions)
    'django.contrib.contenttypes',     # Content type framework (used by admin and permissions)
    'django.contrib.sessions',         # Server-side session storage
    'django.contrib.messages',         # Flash messages framework (success/error alerts)
    'django.contrib.staticfiles',      # Serves CSS/JS/images for admin panel

    # ── Third-Party Apps ──
    'rest_framework',                  # Django REST Framework — builds REST APIs
    'rest_framework_simplejwt',        # JWT (JSON Web Token) authentication
    'rest_framework_simplejwt.token_blacklist',  # Blacklist tokens on logout (security)
    'corsheaders',                     # CORS — allows frontend (port 5173) to call API (port 8000)
    'django_filters',                  # Advanced filtering for API endpoints (?difficulty=easy)

    # ── Our Local Apps (7 microservices + 1 shared core) ──
    'core.apps.CoreConfig',            # Shared models, permissions, pagination, middleware
    'users.apps.UsersConfig',          # User profiles, skills, activity tracking
    'auth_app.apps.AuthAppConfig',     # JWT auth: register, login, logout, password reset
    'content.apps.ContentConfig',      # Courses, modules, lessons, roadmaps
    'practice.apps.PracticeConfig',    # Practice questions, tests, scoring engine
    'interviews.apps.InterviewsConfig',# Mock interviews, mentors, slots, bookings
    'payments.apps.PaymentsConfig',    # Subscription plans, payments, invoices
    'analytics.apps.AnalyticsConfig',  # Performance stats, streaks, leaderboard
]

# ─── MIDDLEWARE ──────────────────────────────────────────────
# Middleware = layers that process EVERY request/response
# They run in ORDER for requests (top → bottom)
# and REVERSE ORDER for responses (bottom → top)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',          # HTTPS redirects, security headers
    'corsheaders.middleware.CorsMiddleware',                  # ← MUST be before CommonMiddleware
    # ↑ Adds Access-Control-Allow-Origin header for cross-origin requests
    # Without this, the React frontend (port 5173) can't call our API (port 8000)
    'django.contrib.sessions.middleware.SessionMiddleware',   # Manages user sessions
    'django.middleware.common.CommonMiddleware',              # URL normalization (trailing slashes)
    'django.middleware.csrf.CsrfViewMiddleware',              # CSRF protection (not used for API, JWT handles security)
    'django.contrib.auth.middleware.AuthenticationMiddleware', # Attaches request.user to every request
    'django.contrib.messages.middleware.MessageMiddleware',   # Flash messages for admin panel
    'django.middleware.clickjacking.XFrameOptionsMiddleware', # Prevents clickjacking (iframe embedding)
    'core.middleware.RequestLoggingMiddleware',               # ← Our custom middleware: logs request method, path, duration
]

# ─── ROOT URL CONFIG ─────────────────────────────────────────
# Points to the main URL router file
# Django starts URL matching from config/urls.py
ROOT_URLCONF = 'config.urls'

# ─── TEMPLATES ───────────────────────────────────────────────
# Template configuration for Django's template engine
# We mostly use this for the admin panel (our frontend is React, not Django templates)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',  # Use Django's template engine
        'DIRS': [],           # Additional template directories (empty = use app defaults)
        'APP_DIRS': True,     # Look for templates in each app's 'templates/' folder
        'OPTIONS': {
            'context_processors': [
                # Context processors make variables available to ALL templates
                'django.template.context_processors.request',           # Makes 'request' available in templates
                'django.contrib.auth.context_processors.auth',          # Makes 'user' and 'perms' available
                'django.contrib.messages.context_processors.messages',  # Makes 'messages' available
            ],
        },
    },
]

# ─── WSGI APPLICATION ────────────────────────────────────────
# Points to the WSGI application in config/wsgi.py
# Used by production servers (Gunicorn, uWSGI)
WSGI_APPLICATION = 'config.wsgi.application'

# ─── CUSTOM USER MODEL ──────────────────────────────────────
# Override Django's default User model with our own
# 'users.User' = the User class in users/models.py
# This allows us to use email as the login field instead of username
# IMPORTANT: This must be set BEFORE running the first migration
AUTH_USER_MODEL = 'users.User'

# ─── PASSWORD VALIDATORS ─────────────────────────────────────
# Rules that Django enforces when users set passwords
# If any validator fails, the password is rejected with an error message
AUTH_PASSWORD_VALIDATORS = [
    # Prevents passwords similar to username, email, first_name, last_name
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    # Minimum 8 characters (Django default)
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    # Checks against a list of 20,000 common passwords ('password123', 'qwerty', etc.)
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    # Rejects passwords that are entirely numeric ('12345678')
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─── REST FRAMEWORK ──────────────────────────────────────────
# Django REST Framework (DRF) global configuration
# These settings apply to ALL API views unless overridden at the view level
REST_FRAMEWORK = {
    # ── Authentication ──
    # HOW we verify who the user is
    # JWTAuthentication: reads the 'Authorization: Bearer <token>' header
    # Every API request must include this header (except AllowAny views)
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),

    # ── Permissions ──
    # WHO can access the API (authorization, not authentication)
    # IsAuthenticated: user must be logged in (have a valid JWT token)
    # Individual views can override this (e.g., AllowAny for public endpoints)
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),

    # ── Rate Limiting (Throttling) ──
    # Prevents abuse by limiting requests per time period
    # Protects against DDoS attacks and brute-force login attempts
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.UserRateThrottle',     # Limits by authenticated user
        'rest_framework.throttling.AnonRateThrottle',     # Limits by IP for anonymous users
    ],
    'DEFAULT_THROTTLE_RATES': {
        'user': '200/min',     # Authenticated users: 200 requests per minute
        'anon': '30/min',      # Anonymous users: 30 requests per minute
        'auth': '5/min',       # Auth endpoints (login/register): 5 per minute (prevent brute force)
    },

    # ── Pagination ──
    # How list endpoints return results (not all at once)
    # Uses our custom pagination class defined in core/pagination.py
    'DEFAULT_PAGINATION_CLASS': 'core.pagination.StandardResultsPagination',
    'PAGE_SIZE': 20,           # Return 20 items per page by default

    # ── Filtering ──
    # Allows clients to filter, search, and order results
    # These work together with filterset_fields, search_fields, ordering_fields in views
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',  # Exact field filtering: ?difficulty=easy
        'rest_framework.filters.SearchFilter',                # Text search: ?search=python
        'rest_framework.filters.OrderingFilter',              # Sorting: ?ordering=-rating
    ],
}

# ─── JWT SETTINGS ─────────────────────────────────────────────
# Configuration for JSON Web Token authentication
# JWT = a signed, encoded string that proves the user's identity
SIMPLE_JWT = {
    # Access token expires in 30 minutes
    # Client must refresh before expiry or user gets logged out
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),

    # Refresh token expires in 7 days
    # Used to get a new access token without re-entering password
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),

    # When refreshing, also issue a NEW refresh token
    # The old refresh token becomes invalid (one-time use)
    'ROTATE_REFRESH_TOKENS': True,

    # After rotation, add the old refresh token to a blacklist
    # Prevents reuse of old tokens (security measure)
    'BLACKLIST_AFTER_ROTATION': True,

    # Token must be prefixed with 'Bearer' in the Authorization header
    # Example: Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
    'AUTH_HEADER_TYPES': ('Bearer',),

    # Use access tokens (not sliding tokens) for authentication
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
}

# ─── CELERY CONFIGURATION ────────────────────────────────────
# Celery = distributed task queue for background jobs
# Uses Redis as both the message broker and result storage

# BROKER = where tasks are QUEUED (Redis database 0)
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')

# BACKEND = where task RESULTS are stored (Redis database 0)
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0')

# Only accept JSON-serialized data (not pickle, which has security risks)
CELERY_ACCEPT_CONTENT = ['json']       # Accept only JSON messages
CELERY_TASK_SERIALIZER = 'json'        # Serialize task data as JSON
CELERY_RESULT_SERIALIZER = 'json'      # Serialize results as JSON
CELERY_TIMEZONE = 'Asia/Kolkata'       # Indian Standard Time (UTC+5:30)

# ─── INTERNATIONALIZATION ─────────────────────────────────────
LANGUAGE_CODE = 'en-us'                # English (United States)
TIME_ZONE = 'Asia/Kolkata'            # Indian Standard Time for datetime operations
USE_I18N = True                        # Enable Django's translation framework
USE_TZ = True                          # Store datetimes in UTC, display in TIME_ZONE

# ─── STATIC FILES ─────────────────────────────────────────────
# Static files = CSS, JavaScript, images that DON'T change per request
# Used by Django admin panel
STATIC_URL = 'static/'                              # URL prefix for static files
STATIC_ROOT = BASE_DIR / 'staticfiles'               # Where collectstatic copies files (for production)

# ─── MEDIA FILES ──────────────────────────────────────────────
# Media files = USER-UPLOADED files (avatars, resumes, course thumbnails)
MEDIA_URL = 'media/'                                 # URL prefix for media files
MEDIA_ROOT = BASE_DIR / 'media'                      # Filesystem path where uploads are saved

# ─── DEFAULT PRIMARY KEY TYPE ─────────────────────────────────
# BigAutoField = 64-bit integer, auto-incrementing
# Supports up to 9.2 quintillion records (more than enough!)
# This is only for models that DON'T explicitly define their own PK
# Our models use UUIDField instead (set in core/models.py)
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ─── LOGGING ──────────────────────────────────────────────────
# Configure how Django logs messages (errors, warnings, info, debug)
LOGGING = {
    'version': 1,                          # Logging config version (always 1)
    'disable_existing_loggers': False,     # Don't disable built-in Django loggers

    'formatters': {
        # Define HOW log messages look
        'verbose': {
            # Example output: [2024-02-21 15:30:45] INFO django.request Processing request
            'format': '[{asctime}] {levelname} {name} {message}',
            'style': '{',                  # Use str.format() style (not % or $)
        },
    },

    'handlers': {
        # Define WHERE log messages go
        'console': {
            'class': 'logging.StreamHandler',   # Output to console (terminal)
            'formatter': 'verbose',             # Use the 'verbose' format above
        },
    },

    # Root logger — catches ALL log messages
    'root': {
        'handlers': ['console'],   # Send to console
        'level': 'INFO',           # Show INFO level and above (INFO, WARNING, ERROR, CRITICAL)
    },

    'loggers': {
        # Database query logger
        # Set to WARNING by default (don't show every SQL query)
        # Can be changed to DEBUG via SQL_DEBUG env var in development.py
        'django.db.backends': {
            'handlers': ['console'],
            'level': 'WARNING',    # Only show database warnings/errors
        },
    },
}
