"""
Core - Custom Permission Classes

Permissions control WHO can access each API endpoint.
Authentication = "who are you?" (JWT token)
Authorization = "what can you do?" (permissions)

HOW DRF PERMISSIONS WORK:
  1. DRF calls has_permission() FIRST (view-level check)
  2. If that passes, DRF calls has_object_permission() (object-level check)
  3. If either returns False → 403 Forbidden response

USAGE IN VIEWS:
  class CourseViewSet(viewsets.ModelViewSet):
      permission_classes = [IsAdminOrReadOnly]  ← apply this permission
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS
# BasePermission = parent class for all custom permissions
# SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS') — methods that don't modify data


class IsOwnerOrReadOnly(BasePermission):
    """Allow ANYONE to read (GET), but only the OWNER can modify (PUT/DELETE).
    
    Use case: Users can view anyone's profile, but only edit their own.
    
    Example:
      GET /api/v1/users/profile/      → anyone can read ✓
      PUT /api/v1/users/profile/      → only the profile owner ✓ (others get 403)
    """

    def has_object_permission(self, request, view, obj):
        # GET, HEAD, OPTIONS are "safe" (read-only) — always allowed
        if request.method in SAFE_METHODS:
            return True
        # For write operations, check if the requesting user owns the object
        # obj.user = the user who owns this object (e.g., profile.user)
        return obj.user == request.user


class IsSubscribed(BasePermission):
    """Only allow PREMIUM (subscribed) users to access the resource.
    
    Use case: Premium courses, advanced practice tests.
    
    Example:
      GET /api/v1/content/courses/system-design-prep/
      → User must have is_premium=True on their profile
    """
    # Custom error message shown when permission is denied (instead of generic 403)
    message = 'A premium subscription is required to access this content.'

    def has_permission(self, request, view):
        # Check if user is authenticated AND has an active premium subscription
        # hasattr() checks if the user object has a 'profile' attribute
        # (profile is created automatically via signal in users/signals.py)
        return (
            request.user.is_authenticated
            and hasattr(request.user, 'profile')
            and request.user.profile.is_premium
        )


class IsMentor(BasePermission):
    """Only allow users who are registered MENTORS.
    
    Use case: Only mentors can submit interview feedback.
    
    Example:
      POST /api/v1/interviews/feedback/<booking_id>/
      → User must have a mentor_profile (be a registered mentor)
    """

    def has_permission(self, request, view):
        # Check if user has a 'mentor_profile' (OneToOneField in Mentor model)
        # If the user is a mentor, they'll have user.mentor_profile
        # hasattr() returns False if the user doesn't have this attribute
        return (
            request.user.is_authenticated
            and hasattr(request.user, 'mentor_profile')
        )


class IsAdminOrReadOnly(BasePermission):
    """Anyone can READ, but only ADMIN/STAFF can write (create/update/delete).
    
    Use case: Public content (courses, tags, categories) that only admins can modify.
    
    Example:
      GET /api/v1/content/categories/  → anyone can read ✓
      POST /api/v1/content/categories/ → only admin/staff ✓ (others get 403)
    """

    def has_permission(self, request, view):
        # Safe methods (GET, HEAD, OPTIONS) are always allowed
        if request.method in SAFE_METHODS:
            return True
        # Write operations require the user to be staff (is_staff=True)
        # is_staff is set when creating the user (admin user)
        return request.user and request.user.is_staff
