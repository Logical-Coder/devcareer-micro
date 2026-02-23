#!/usr/bin/env python
# ↑ Shebang line - tells the OS to run this file with Python (on Linux/Mac)
# On Windows this is ignored, but it's good practice for cross-platform compatibility

"""Django's command-line utility for administrative tasks."""
# ↑ Module-level docstring - describes what this file does
# manage.py is the entry point for ALL Django management commands:
#   python manage.py runserver     → Start dev server
#   python manage.py migrate       → Apply database migrations
#   python manage.py createsuperuser → Create admin user
#   python manage.py seed_data     → Our custom seed command

import os      # os module provides operating system utilities (env variables, paths)
import sys     # sys module provides access to command-line arguments (sys.argv)


def main():
    """Run administrative tasks."""
    # Set DJANGO_SETTINGS_MODULE environment variable
    # This tells Django WHERE to find the project settings
    # 'config.settings' points to config/settings/__init__.py
    # setdefault() only sets it if it's NOT already set (won't override env vars)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    try:
        # Import Django's management command executor
        # This function reads sys.argv (command-line arguments) and runs the appropriate command
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # If Django is not installed, give a helpful error message
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc  # "from exc" chains the exceptions for better debugging

    # Execute the management command
    # sys.argv = ['manage.py', 'runserver'] → runs the 'runserver' command
    # sys.argv = ['manage.py', 'migrate'] → runs the 'migrate' command
    execute_from_command_line(sys.argv)


# Python entry point - this block runs only when the file is executed directly
# (not when imported as a module by another file)
if __name__ == '__main__':
    main()
