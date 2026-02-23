"""
Users Service - Signals

Django SIGNALS allow certain actions to happen AUTOMATICALLY when events occur.
They implement the OBSERVER PATTERN — "when X happens, do Y".

SIGNAL TYPES:
  post_save   → fires AFTER a model instance is saved to the database
  pre_save    → fires BEFORE saving
  post_delete → fires AFTER deletion
  pre_delete  → fires BEFORE deletion

THIS FILE:
  When a User is created → automatically create a UserProfile for them.
  This ensures EVERY user always has a profile (no orphaned users without profiles).

CONNECTION:
  This module is imported in users/apps.py → ready() method
  That import triggers the @receiver decorator, which connects the signal.
"""

from django.db.models.signals import post_save  # Signal fired after Model.save()
from django.dispatch import receiver              # Decorator to register a signal handler
from django.conf import settings                   # For AUTH_USER_MODEL
from .models import UserProfile                    # The profile model to auto-create


# @receiver(signal, sender) connects this function to the signal
# post_save → runs after ANY model's save() method
# sender=settings.AUTH_USER_MODEL → only trigger for User model saves (not ALL models)
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    """Automatically create a UserProfile when a new User is created.
    
    Args:
        sender: The model class that sent the signal (User)
        instance: The actual User instance that was saved
        created: Boolean — True if this is a NEW record, False if updating existing
        **kwargs: Extra keyword arguments (we don't use them but they're required)
    
    FLOW:
      1. User.objects.create(email='john@test.com', ...) → saves to DB
      2. post_save signal fires → this function is called
      3. If created=True → create a UserProfile linked to this user
      4. If created=False → user was updated, do nothing (profile already exists)
    """
    if created:
        # Only create a profile for NEWLY created users
        # UserProfile(user=instance) links the profile to the user via OneToOneField
        UserProfile.objects.create(user=instance)
