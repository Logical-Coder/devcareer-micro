"""
Core - Custom Pagination Classes

Pagination = breaking large result sets into smaller pages.
Without pagination, fetching 10,000 courses would be extremely slow.
With pagination, we return 20 at a time, and the client requests the next page.

HOW IT WORKS:
  GET /api/v1/content/courses/?page=1         → items 1-20
  GET /api/v1/content/courses/?page=2         → items 21-40
  GET /api/v1/content/courses/?page_size=50   → override: 50 items per page

API RESPONSE FORMAT:
  {
    "count": 150,                    ← total number of items
    "next": "/api/v1/courses/?page=2",  ← URL for next page (null if last page)
    "previous": null,                ← URL for previous page (null if first page)
    "results": [...]                 ← the actual data items
  }
"""

from rest_framework.pagination import PageNumberPagination  # DRF's built-in paginator


class StandardResultsPagination(PageNumberPagination):
    """Standard pagination — 20 items per page (default for most endpoints)."""
    page_size = 20                         # Default number of items per page
    page_size_query_param = 'page_size'    # Allow client to override: ?page_size=10
    max_page_size = 100                    # Client can request at most 100 items per page


class SmallResultsPagination(PageNumberPagination):
    """Small pagination — 10 items per page (for endpoints with heavy data)."""
    page_size = 10                         # Fewer items per page
    page_size_query_param = 'page_size'    # Client can override
    max_page_size = 50                     # Max 50


class LargeResultsPagination(PageNumberPagination):
    """Large pagination — 50 items per page (for lightweight data like tags)."""
    page_size = 50                         # More items per page
    page_size_query_param = 'page_size'    # Client can override
    max_page_size = 200                    # Max 200
