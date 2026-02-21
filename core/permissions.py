"""
Core - Custom Permissions
"""
from rest_framework.permissions import BasePermission


class IsOwnerOrReadOnly(BasePermission):
    """Allow only the owner of an object to edit it."""
    def has_object_permission(self, request, view, obj):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return obj.user == request.user


class IsSubscribed(BasePermission):
    """Allow access only to users with an active subscription."""
    message = 'You need an active subscription to access this resource.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return hasattr(request.user, 'profile') and request.user.profile.is_premium


class IsMentor(BasePermission):
    """Allow access only to mentors."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return hasattr(request.user, 'mentor_profile')


class IsAdminOrReadOnly(BasePermission):
    """Allow full access to admins, read-only to others."""
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return request.user and request.user.is_staff
