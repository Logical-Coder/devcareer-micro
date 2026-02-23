"""
WSGI config for DevElevate project.

WSGI = Web Server Gateway Interface
It's the STANDARD interface between Python web apps and web servers.

HOW IT WORKS:
  1. Web server (Gunicorn/uWSGI) receives HTTP request
  2. Server calls the WSGI 'application' callable
  3. Django processes the request (middleware → URL routing → view → response)
  4. Server sends the HTTP response back to the client

USED IN PRODUCTION:
  gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
  ↑ This tells Gunicorn to use the 'application' object from this file

NOT USED IN DEVELOPMENT:
  'python manage.py runserver' uses its own built-in WSGI server

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os  # Operating system module, used for environment variables

from django.core.wsgi import get_wsgi_application  # Creates the WSGI application callable

# Set the Django settings module (same as manage.py)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Create the WSGI application object
# This object is what Gunicorn calls to handle each incoming request
# It initializes Django (loads settings, middleware, URL config) on first call
application = get_wsgi_application()
