import time
import logging
from django.db import connection

logger = logging.getLogger(__name__)

def query_debugger(func):
    def wrapper(*args, **kwargs):
        start_queries = len(connection.queries)
        start_time = time.time()

        result = func(*args, **kwargs)

        end_time = time.time()
        end_queries = len(connection.queries)

        logger.info(
            f"{func.__name__} | Queries: {end_queries - start_queries} | "
            f"Time: {end_time - start_time}"
        )

        return result
    return wrapper




from django.core.cache import cache
from functools import wraps

def cache_result(timeout=300):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{args}:{kwargs}"
            data = cache.get(key)

            if data:
                return data

            data = func(*args, **kwargs)
            cache.set(key, data, timeout)
            return data
        return wrapper
    return decorator