"""
Core - Base Models

This module provides ABSTRACT base models that other apps inherit from.
Abstract models don't create their own database tables — they just give
fields and behavior to child models.

DESIGN PATTERN: DRY (Don't Repeat Yourself)
Instead of adding id, created_at, updated_at to EVERY model,
we define them ONCE here and inherit them.

INHERITANCE HIERARCHY:
  TimeStampedModel (id, created_at, updated_at)
    └── SoftDeleteModel (+ is_active, deleted_at)

USAGE IN OTHER APPS:
  class Course(SoftDeleteModel):   → Gets id, created_at, updated_at, is_active, deleted_at
  class Booking(TimeStampedModel): → Gets id, created_at, updated_at
"""

import uuid             # UUID = Universally Unique Identifier (random 128-bit ID)
from django.db import models  # Django's ORM (Object-Relational Mapper) for database models


class TimeStampedModel(models.Model):
    """Abstract base model with UUID primary key and created/updated timestamps.
    
    ALL models in the project inherit from this (directly or via SoftDeleteModel).
    """

    # ── UUID Primary Key ──
    # UUIDField = stores a 128-bit UUID like '550e8400-e29b-41d4-a716-446655440000'
    # primary_key=True → this IS the primary key (replaces Django's default auto-incrementing int id)
    # default=uuid.uuid4 → auto-generate a random UUID when creating a new record
    # editable=False → cannot be changed after creation (immutable)
    # WHY UUID instead of integer?
    #   1. Can't guess IDs (security: no /api/users/1, /api/users/2 enumeration)
    #   2. Can generate IDs on the client side (before saving to DB)
    #   3. No conflicts when merging databases from multiple servers
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # ── Timestamps ──
    # auto_now_add=True → set to current datetime when record is CREATED (never changes)
    # db_index=True → create a database index on this column (faster queries when sorting by date)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    # auto_now=True → update to current datetime EVERY time the record is saved
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # abstract = True → this model does NOT create its own database table
        # It only serves as a base class for other models to inherit from
        abstract = True

        # Default ordering for queries that don't specify their own
        # '-created_at' = newest first (the '-' means descending)
        ordering = ['-created_at']


class SoftDeleteModel(TimeStampedModel):
    """Abstract model with SOFT DELETE support.
    
    Soft Delete = instead of permanently deleting a record from the database,
    we just mark it as inactive (is_active=False) and record WHEN it was deleted.
    
    WHY SOFT DELETE?
      1. Data recovery: accidentally deleted data can be restored
      2. Audit trail: we know WHEN something was deleted
      3. Referential integrity: other records that reference this one don't break
      4. Analytics: we can still analyze deleted data
    
    Used by: Course, Roadmap (things that shouldn't be permanently deleted)
    """

    # is_active=True → record is visible and functional
    # is_active=False → record is "deleted" (hidden from regular queries)
    # db_index=True → index for fast filtering: Course.objects.filter(is_active=True)
    is_active = models.BooleanField(default=True, db_index=True)

    # When was this record soft-deleted?
    # null=True → this column can be NULL in the database (not deleted yet)
    # blank=True → this field can be left empty in forms/serializers
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True  # Don't create a table for this model either

    def soft_delete(self):
        """Mark this record as deleted without removing it from the database."""
        from django.utils import timezone  # Import here to avoid circular imports

        self.is_active = False                          # Mark as inactive
        self.deleted_at = timezone.now()                # Record deletion time
        # update_fields = ONLY update these 3 columns (not all columns)
        # This is more efficient than saving the entire row
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
