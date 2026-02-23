"""
Auth Service - Serializers

Handles validation for all authentication-related requests:
  - Register (with password confirmation)
  - Login (email + password)
  - Logout
  - Change password
  - Password reset (TODO)
  
VALIDATION FLOW:
  1. Client sends JSON → Serializer.is_valid() runs field-level validation
  2. Individual validate_<field>() methods run for custom field rules
  3. validate() method runs for cross-field validation (e.g., password == confirm_password)
  4. If any validation fails → 400 Bad Request with error details
"""

from rest_framework import serializers           # DRF serializers
from django.contrib.auth import get_user_model    # Get our custom User model
from django.contrib.auth.password_validation import validate_password  # Django's password rules

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    """Validates registration data and creates a new user.
    
    EXPECTED INPUT:
      {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "SecureP@ss123",
        "password_confirm": "SecureP@ss123"
      }
    
    VALIDATION RULES:
      - Email must be unique (no duplicate accounts)
      - Password must pass Django's validators (8+ chars, not common, etc.)
      - password_confirm must match password
    
    NOTE: This is a plain Serializer (not ModelSerializer)
    because we need custom create() logic (set_password for hashing).
    """

    # Define each field with its type and constraints
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()                    # Validates email format (has @)
    password = serializers.CharField(
        write_only=True,                                # Never included in API responses (security!)
        validators=[validate_password]                   # Run Django's password validators
    )
    password_confirm = serializers.CharField(write_only=True)  # Also write-only

    def validate_email(self, value):
        """Custom validation for the email field.
        
        Called automatically by is_valid() for the 'email' field.
        DRF convention: validate_<field_name>() for field-specific validation.
        """
        # Check if a user with this email already exists
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value  # Return the validated value (required)

    def validate(self, data):
        """Cross-field validation — runs AFTER individual field validations.
        
        Used for validations that involve MULTIPLE fields
        (e.g., comparing password and password_confirm).
        """
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        """Create a new User from the validated data.
        
        Called by serializer.save() in the view.
        
        IMPORTANT: We use create_user() instead of User.objects.create()
        because create_user() HASHES the password before saving.
        User.objects.create() would store the password in PLAIN TEXT (huge security risk!).
        """
        # Remove password_confirm — it's not a User model field
        validated_data.pop('password_confirm')

        # create_user() does 3 things:
        #   1. Creates User instance with the given fields
        #   2. HASHES the password using PBKDF2 algorithm
        #   3. Saves to database
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Validates login credentials.
    
    EXPECTED INPUT:
      {
        "email": "john@example.com",
        "password": "SecureP@ss123"
      }
    
    Authentication happens in the VIEW, not here.
    The serializer only validates that both fields are provided.
    """
    email = serializers.EmailField()              # Validates email format
    password = serializers.CharField()             # No write_only needed — this is input-only anyway


class PasswordResetRequestSerializer(serializers.Serializer):
    """Validates password reset request (forgot password).
    
    EXPECTED INPUT:
      {"email": "john@example.com"}
    
    The system sends a reset link to this email (if the account exists).
    We don't throw an error for non-existent emails — this prevents
    user enumeration attacks (attacker can't determine if an email is registered).
    """
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Validates the actual password reset (after clicking the email link).
    
    EXPECTED INPUT:
      {
        "token": "abc123...",
        "new_password": "NewSecureP@ss456"
      }
    """
    token = serializers.CharField()                           # Reset token from the email link
    new_password = serializers.CharField(
        validators=[validate_password]                        # Must pass Django's password rules
    )


class ChangePasswordSerializer(serializers.Serializer):
    """Validates password change for logged-in users.
    
    EXPECTED INPUT:
      {
        "old_password": "OldP@ss123",
        "new_password": "NewP@ss456"
      }
    
    The old_password is verified in the VIEW to ensure the user knows their current password.
    """
    old_password = serializers.CharField()                    # Current password (for verification)
    new_password = serializers.CharField(
        validators=[validate_password]                        # New password must pass validators
    )
