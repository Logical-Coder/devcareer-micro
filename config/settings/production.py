"""
DevElevate - Production Settings

These settings are for DEPLOYMENT (live server).
Major differences from development:
  - DEBUG = False (no error details shown to users)
  - HTTPS enforced (SSL redirect, secure cookies)
  - CORS restricted to specific domains
  - Database connection pooling (better performance)
  - Security headers (HSTS, XSS filter, nosniff)

TO USE: Set environment variable DJANGO_SETTINGS_MODULE=config.settings.production
"""

# Import everything from base.py first
from .base import *  # noqa: F401, F403

# ─── DEBUG OFF ───────────────────────────────────────────────
# NEVER True in production — exposed error details are a security risk
DEBUG = False

# ─── ALLOWED HOSTS ───────────────────────────────────────────
# Only allow requests from specific domains
# Set via environment variable: ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
# split(',') turns the comma-separated string into a list
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

# ─── CORS ─────────────────────────────────────────────────────
# In production, only allow requests from our frontend domain(s)
# Set via environment variable: CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',')

# ─── SECURITY SETTINGS ──────────────────────────────────────
# These headers protect against common web attacks

# XSS (Cross-Site Scripting) protection
# Browser will block pages with detected XSS attacks
SECURE_BROWSER_XSS_FILTER = True

# Prevent MIME type sniffing
# Browser won't guess content types (prevents script injection via file uploads)
SECURE_CONTENT_TYPE_NOSNIFF = True

# Session cookie only sent over HTTPS (not HTTP)
# Prevents session hijacking via unencrypted connections
SESSION_COOKIE_SECURE = True

# CSRF cookie only sent over HTTPS
CSRF_COOKIE_SECURE = True

# Redirect all HTTP requests to HTTPS
SECURE_SSL_REDIRECT = True

# HSTS = HTTP Strict Transport Security
# Tells browsers to ONLY use HTTPS for this domain
SECURE_HSTS_SECONDS = 31536000  # 1 year (365 days × 24 hours × 60 min × 60 sec)

# Apply HSTS to all subdomains too
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Allow browsers to add this domain to their built-in HSTS preload list
# This means HTTPS is enforced even on the FIRST visit
SECURE_HSTS_PRELOAD = True

# ─── DATABASE (with Connection Pooling) ──────────────────────
# Production uses environment variables for ALL database credentials
# Connection pooling keeps database connections alive between requests
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),        # Must be set in environment
        'USER': os.environ.get('DB_USER'),         # Must be set in environment
        'PASSWORD': os.environ.get('DB_PASSWORD'), # Must be set in environment
        'HOST': os.environ.get('DB_HOST'),         # Must be set in environment
        'PORT': os.environ.get('DB_PORT', '5432'), # Default PostgreSQL port
        # ── Connection Pooling ──
        'CONN_MAX_AGE': 600,    # Keep connections alive for 10 minutes
        # Without pooling: new TCP connection for EVERY request (slow)
        # With pooling: reuse existing connections (fast)
        'OPTIONS': {
            'connect_timeout': 10,  # Fail fast if DB unreachable (10 seconds max)
        },
    }
}

# ─── CACHE ────────────────────────────────────────────────────
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL'),  # Must be set in environment
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# ─── STATIC FILES ─────────────────────────────────────────────
# ManifestStaticFilesStorage appends a hash to filenames for cache busting
# e.g., style.css → style.a3b4c5d6.css
# Browser caches the file forever, and when file changes, the hash changes
# so the browser fetches the new version
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'
