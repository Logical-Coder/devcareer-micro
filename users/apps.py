"""
Users Service - App Configuration

Every Django app has an AppConfig class that configures the app.
This file is referenced in INSTALLED_APPS (settings/base.py) as 'users.apps.UsersConfig'.

KEY PURPOSES:
  1. Set the app name and label
  2. Configure the default primary key field type
  3. Import signal handlers when the app is ready
"""

from django.apps import AppConfig  # Base class for app configuration


class UsersConfig(AppConfig):
    """Configuration for the users app."""

    # Default primary key field type for models in this app
    # BigAutoField = 64-bit auto-incrementing integer
    # (Our models override this with UUIDField anyway)
    default_auto_field = 'django.db.models.BigAutoField'

    # Internal name of the app — must match the app directory name
    name = 'users'

    def ready(self):
        """Called when Django starts and this app is fully loaded.
        
        This is the correct place to import signal handlers.
        Importing signals here connects them to the signal dispatcher.
        
        WHY HERE and not at module level?
          - At module level, the models might not be ready yet
          - ready() is guaranteed to run AFTER all models are loaded
          - This prevents import errors and circular import issues
        """
        import users.signals  # noqa: F401
        # ↑ This import triggers @receiver decorators in signals.py
        # noqa: F401 tells the linter to ignore "imported but unused" warning
        # (We don't USE the module directly — the import itself has the side effect
        #  of connecting the signal handlers)
