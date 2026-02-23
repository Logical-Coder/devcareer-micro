# config/__init__.py
# This file makes the 'config' directory a Python package.
# It also ensures Celery is loaded when Django starts.

# Import the Celery app instance from config/celery.py
# and make it available as 'celery_app' at the package level.
# This import MUST happen here so that Celery's @shared_task decorator
# knows which Celery app to use when defining tasks in any Django app.
from .celery import app as celery_app

# __all__ defines what gets exported when someone does "from config import *"
# We only want to export 'celery_app'
__all__ = ('celery_app',)
