"""
ASGI config for DevElevate project.

ASGI = Asynchronous Server Gateway Interface
It's the ASYNC version of WSGI — supports WebSockets, long-polling, and async views.

CURRENTLY we use WSGI (Gunicorn), but ASGI would be needed for:
  - Real-time chat (WebSockets)
  - Live notifications (Server-Sent Events)  
  - Async views with Django Channels

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os  # Operating system module

from django.core.asgi import get_asgi_application  # Creates the ASGI application callable

# Set the Django settings module (same as manage.py and wsgi.py)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Create the ASGI application object
# Similar to WSGI but supports async protocols
application = get_asgi_application()
