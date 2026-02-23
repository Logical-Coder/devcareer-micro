"""
DevElevate - Development Settings

These settings are ONLY for LOCAL DEVELOPMENT.
They extend base.py with development-specific values:
  - DEBUG = True (shows detailed error pages)
  - All CORS origins allowed (React dev server on port 5173)
  - PostgreSQL on localhost
  - Redis on localhost
  - Console email backend (emails printed to terminal, not sent)
"""

# Import everything from base.py first
# The * import brings in ALL variables defined in base.py
# (INSTALLED_APPS, MIDDLEWARE, REST_FRAMEWORK, etc.)
from .base import *  # noqa: F401, F403 — suppress lint warnings for wildcard import

# ─── DEBUG MODE ──────────────────────────────────────────────
# DEBUG = True enables:
#   1. Detailed error pages with stack traces in the browser
#   2. Django Debug Toolbar support
#   3. Static file serving from runserver
#   4. More verbose logging
# WARNING: NEVER set DEBUG=True in production (exposes sensitive info)
DEBUG = True

# ─── ALLOWED HOSTS ───────────────────────────────────────────
# Which hostnames/IPs can access this Django server
# '*' = allow ALL hosts (fine for development, dangerous for production)
# In production, this should be: ['yourdomain.com', 'www.yourdomain.com']
ALLOWED_HOSTS = ['*']

# ─── CORS SETTINGS ──────────────────────────────────────────
# CORS = Cross-Origin Resource Sharing
# The browser blocks requests from one origin (http://localhost:5173)
# to another origin (http://localhost:8000) unless CORS headers are set.
# CORS_ALLOW_ALL_ORIGINS = True → any origin can make requests
# IMPORTANT: Only safe for development! Production uses specific origins.
CORS_ALLOW_ALL_ORIGINS = True

# ─── DATABASE ─────────────────────────────────────────────────
# PostgreSQL database configuration for development
# Uses environment variables with sensible defaults for local development
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # Database engine (PostgreSQL adapter)
        # os.environ.get('VAR', 'default') reads from environment, falls back to default
        'NAME': os.environ.get('DB_NAME', 'devcareer'),      # Database name
        'USER': os.environ.get('DB_USER', 'postgres'),       # Database user
        'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),# Database password
        'HOST': os.environ.get('DB_HOST', 'localhost'),       # Database server address
        'PORT': os.environ.get('DB_PORT', '5432'),            # PostgreSQL default port
    }
}

# ─── CACHE ────────────────────────────────────────────────────
# Redis cache configuration
# Redis is an in-memory data store — extremely fast for caching
# We use Redis database 1 for caching (database 0 is for Celery)
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',                    # Redis cache backend
        'LOCATION': os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/1'),  # Redis URL with DB number
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',       # Connection client class
        }
    }
}

# ─── EMAIL BACKEND ────────────────────────────────────────────
# In development, emails are printed to the terminal instead of actually sent
# This lets you see email content (verification links, password resets) without
# configuring an SMTP server
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# ─── SQL DEBUGGING ────────────────────────────────────────────
# If SQL_DEBUG environment variable is set, log every raw SQL query
# Useful for finding N+1 query problems and optimizing database access
# Usage: SQL_DEBUG=1 python manage.py runserver
# LOGGING dict comes from base.py (imported via *)
LOGGING['loggers']['django.db.backends']['level'] = 'DEBUG' if os.environ.get('SQL_DEBUG') else 'WARNING'
