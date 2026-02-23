"""
Core - Custom Decorators

Decorators are functions that WRAP other functions to add extra behavior
WITHOUT modifying the original function's code.

SYNTAX:
  @decorator_name        ← syntactic sugar
  def my_function():     ← the function being decorated
      ...

  Is equivalent to:
  my_function = decorator_name(my_function)

DECORATORS IN THIS FILE:
  1. query_debugger  → Logs all SQL queries executed by a function
  2. cache_result    → Caches function results in Redis to avoid repeated computation
"""

import time           # For measuring execution time
import logging        # Python's logging module
import functools      # functools.wraps preserves the original function's name and docstring
from django.db import connection, reset_queries  # connection.queries contains SQL query log
from django.core.cache import cache              # Django's cache framework (Redis in our case)

# Get a logger named 'core.decorators' for this module
logger = logging.getLogger(__name__)


def query_debugger(func):
    """Decorator that logs all SQL queries executed within a function.
    
    USE CASE: Find N+1 query problems and optimize database access.
    
    N+1 PROBLEM EXAMPLE:
      courses = Course.objects.all()       # 1 query
      for course in courses:
          print(course.author.name)         # N queries (1 per course!)
      # Total: N+1 queries → SLOW
      
      FIX with select_related:
      courses = Course.objects.select_related('author').all()  # 1 query total → FAST
    
    USAGE:
      @query_debugger
      def get_courses(request):
          ...
    
    OUTPUT:
      [QUERY DEBUG] get_courses | 3 queries | 12.50ms
    """

    @functools.wraps(func)  # Preserve the original function's __name__ and __doc__
    def wrapper(*args, **kwargs):
        # Reset Django's internal SQL query log
        # connection.queries accumulates ALL queries; we want to count only this function's
        reset_queries()

        # Record start time
        start_time = time.time()

        # Execute the original function
        result = func(*args, **kwargs)

        # Calculate execution time
        end_time = time.time()
        duration = (end_time - start_time) * 1000  # Convert to milliseconds

        # Count how many SQL queries were executed
        queries = connection.queries  # List of dicts: [{'sql': '...', 'time': '0.001'}, ...]

        # Log the results
        logger.debug(
            f'[QUERY DEBUG] {func.__name__} '            # Function name
            f'| {len(queries)} queries '                  # Number of SQL queries
            f'| {duration:.2f}ms'                         # Time in milliseconds (2 decimals)
        )

        return result

    return wrapper  # Return the wrapped function


def cache_result(timeout=300, key_prefix=''):
    """Decorator FACTORY that caches function results in Redis.
    
    This is a DECORATOR FACTORY (a function that RETURNS a decorator)
    because we need to accept arguments (timeout, key_prefix).
    
    HOW CACHING WORKS:
      1. First call: function runs, result is saved in Redis for 'timeout' seconds
      2. Subsequent calls (within timeout): result is READ from Redis (no computation)
      3. After timeout: cache expires, function runs again
    
    USAGE:
      @cache_result(timeout=600, key_prefix='leaderboard')
      def get_leaderboard():
          ...  # Expensive database query
    
    Args:
        timeout: How long to cache the result in seconds (default 300 = 5 minutes)
        key_prefix: Prefix for the cache key (for namespacing)
    """

    def decorator(func):
        @functools.wraps(func)  # Preserve original function metadata
        def wrapper(*args, **kwargs):
            # Build a unique cache key from the function name and prefix
            # Example: 'leaderboard:get_leaderboard'
            cache_key = f'{key_prefix}:{func.__name__}' if key_prefix else func.__name__

            # Try to get cached result from Redis
            cached = cache.get(cache_key)  # Returns None if key doesn't exist or has expired

            if cached is not None:
                # Cache HIT — return cached result without running the function
                return cached

            # Cache MISS — run the function and cache the result
            result = func(*args, **kwargs)

            # Store result in Redis with the specified timeout
            # cache.set(key, value, timeout_seconds)
            cache.set(cache_key, result, timeout)

            return result

        return wrapper

    return decorator  # Return the decorator (which will wrap the actual function)