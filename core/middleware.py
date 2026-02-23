"""
Core - Request Logging Middleware

Middleware is code that runs on EVERY request/response cycle.
This middleware logs HTTP requests for debugging and monitoring.

MIDDLEWARE FLOW:
  Request → SecurityMiddleware → CORS → Session → Common → CSRF → Auth → Messages → Clickjacking
  → RequestLoggingMiddleware → URL Router → View → Response (same chain in reverse)

WHAT THIS LOGS:
  INFO | GET /api/v1/content/courses/ | 200 | 45ms
  INFO | POST /api/v1/auth/login/ | 200 | 120ms
  WARNING | GET /api/v1/non-existent/ | 404 | 5ms

REGISTERED IN:
  config/settings/base.py → MIDDLEWARE list
"""

import time     # time.time() gives seconds since epoch (for measuring duration)
import logging  # Python's built-in logging module

# Get a logger instance named after this module
# Log messages will include 'core.middleware' as the source
logger = logging.getLogger(__name__)  # __name__ = 'core.middleware'


class RequestLoggingMiddleware:
    """Logs every HTTP request with method, path, status code, and duration.
    
    Django middleware uses the "callable" pattern:
      1. __init__() is called ONCE when the server starts
      2. __call__() is called for EVERY request
    """

    def __init__(self, get_response):
        """Called once when Django starts.
        
        Args:
            get_response: callable that passes the request to the next middleware
                          (or the view if this is the last middleware)
        """
        self.get_response = get_response  # Store the next middleware/view callable

    def __call__(self, request):
        """Process each request. Called for every single HTTP request.
        
        Args:
            request: Django HttpRequest object containing method, path, headers, body, user
        
        Returns:
            HttpResponse object (from the view, possibly modified by other middleware)
        """
        # ── Record start time ──
        start_time = time.time()  # High-precision timestamp in seconds

        # ── Pass request to the next middleware (and eventually the view) ──
        # This call blocks until the view returns a response
        response = self.get_response(request)

        # ── Calculate duration ──
        # Multiply by 1000 to convert seconds to milliseconds
        # .0f = no decimal places
        duration = (time.time() - start_time) * 1000  # milliseconds

        # ── Log the request details ──
        # request.method = 'GET', 'POST', 'PUT', 'DELETE', etc.
        # request.get_full_path() = '/api/v1/content/courses/?page=2' (includes query string)
        # response.status_code = 200, 201, 400, 401, 403, 404, 500, etc.
        logger.info(
            f'{request.method} {request.get_full_path()} '
            f'| {response.status_code} | {duration:.0f}ms'
        )

        return response  # Return the response to the previous middleware
