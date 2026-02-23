"""
Celery configuration for DevElevate.

Celery is a DISTRIBUTED TASK QUEUE that lets you run tasks ASYNCHRONOUSLY
(in the background), outside the normal request-response cycle.

USE CASES in this project:
  - Sending email notifications (registration, password reset)
  - Updating leaderboard rankings periodically
  - Expiring subscriptions that have passed their end date
  - Aggregating analytics/performance data

HOW IT WORKS:
  1. Django view queues a task → Redis (the message broker)
  2. Celery worker picks up the task from Redis → executes it
  3. Result is stored in Redis (the result backend)

COMMANDS:
  celery -A config worker -l info     → Start the worker (processes tasks)
  celery -A config beat -l info       → Start the scheduler (periodic tasks)
"""

import os                    # Operating system module, used to set environment variables
from celery import Celery    # Import the Celery class from the celery library

# Tell Celery which Django settings to use
# Same pattern as manage.py — points to our settings package
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Create a new Celery application instance named 'devcareer'
# This name appears in logs and monitoring tools
app = Celery('devcareer')

# Load Celery configuration from Django settings
# 'django.conf:settings' → Look in Django's settings module
# namespace='CELERY' → Only use settings that start with "CELERY_"
#   e.g., CELERY_BROKER_URL, CELERY_RESULT_BACKEND in settings/base.py
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django apps
# Celery looks for a tasks.py file in each app (e.g., users/tasks.py)
# Any function decorated with @shared_task will be found automatically
app.autodiscover_tasks()


# A simple debug task to verify Celery is working
# @app.task = Register this function as a Celery task
# bind=True → The first argument 'self' is the task instance (gives access to task metadata)
# ignore_result=True → Don't save the return value to Redis (saves memory)
@app.task(bind=True, ignore_result=True)
def debug_task(self):
    # self.request contains info about the current task execution
    # !r = repr() format — shows full details including task ID, args, kwargs
    print(f'Request: {self.request!r}')
