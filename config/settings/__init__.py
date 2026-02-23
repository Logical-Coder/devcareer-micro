# config/settings/__init__.py
#
# This file makes 'config/settings/' a Python PACKAGE.
# When Django looks for 'config.settings', it finds this __init__.py
#
# PATTERN: Settings split into multiple files:
#   base.py        → Common settings shared by ALL environments
#   development.py → Dev-only settings (DEBUG=True, console emails, etc.)
#   production.py  → Production settings (DEBUG=False, HTTPS, security headers)
#
# This __init__.py imports development.py by default (for local development)
# In production, set DJANGO_SETTINGS_MODULE=config.settings.production

from .development import *  # Import ALL settings from development.py (which already imports base.py)
