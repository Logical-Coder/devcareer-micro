"""
Auth Service - Views

Handles all authentication operations:
  - Register  → POST /api/v1/auth/register/    → Create account + return JWT tokens
  - Login     → POST /api/v1/auth/login/        → Verify credentials + return JWT tokens
  - Logout    → POST /api/v1/auth/logout/       → Blacklist the refresh token
  - Refresh   → POST /api/v1/auth/refresh/      → Get new access token using refresh token
  - Change PW → POST /api/v1/auth/change-password/ → Update password (requires old password)

JWT TOKEN FLOW:
  1. User logs in → receives access_token (30 min) + refresh_token (7 days)
  2. Client sends access_token in every request header: Authorization: Bearer <token>
  3. When access_token expires → client sends refresh_token to get a new access_token
  4. When user logs out → refresh_token is BLACKLISTED (can't be reused)
"""

from rest_framework import status                # HTTP status codes (200, 201, 400, etc.)
from rest_framework.response import Response     # DRF JSON response
from rest_framework.views import APIView         # Base class for API views
from rest_framework.permissions import IsAuthenticated, AllowAny  # Permission classes
from rest_framework_simplejwt.tokens import RefreshToken          # JWT token generator
from rest_framework_simplejwt.views import TokenRefreshView       # Built-in refresh view
from rest_framework_simplejwt.exceptions import TokenError        # Error for invalid tokens
from django.contrib.auth import authenticate     # Django's authenticate() function

from .serializers import (
    RegisterSerializer, LoginSerializer, ChangePasswordSerializer,
)


class RegisterView(APIView):
    """Create a new user account and return JWT tokens.
    
    POST /api/v1/auth/register/
    
    Request:
      {"username": "john", "email": "john@test.com", "password": "...", "password_confirm": "..."}
    
    Response (201):
      {
        "user": {"id": "...", "username": "john", "email": "john@test.com"},
        "tokens": {"access": "eyJ...", "refresh": "eyJ..."}
      }
    """
    # AllowAny → no authentication needed (user is creating an account, they don't have a token yet)
    permission_classes = [AllowAny]

    def post(self, request):
        """Handle POST request for user registration."""
        # 1. Validate the request data using RegisterSerializer
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # raise_exception=True → automatically returns 400 with errors if validation fails

        # 2. Create the user (serializer.save() calls RegisterSerializer.create())
        user = serializer.save()

        # 3. Generate JWT tokens for the new user
        # RefreshToken.for_user(user) creates a refresh token linked to this user
        refresh = RefreshToken.for_user(user)

        # 4. Return the user data and tokens
        return Response({
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
            },
            'tokens': {
                'access': str(refresh.access_token),    # Short-lived (30 min)
                'refresh': str(refresh),                 # Long-lived (7 days)
            }
        }, status=status.HTTP_201_CREATED)  # 201 = resource created successfully


class LoginView(APIView):
    """Authenticate user and return JWT tokens.
    
    POST /api/v1/auth/login/
    
    Request:
      {"email": "john@test.com", "password": "SecureP@ss123"}
    
    Response (200):
      {
        "user": {"id": "...", "username": "john", "email": "john@test.com"},
        "tokens": {"access": "eyJ...", "refresh": "eyJ..."},
        "message": "Login successful"
      }
    
    Response (401):
      {"error": "Invalid credentials"}
    """
    permission_classes = [AllowAny]  # No authentication needed for login

    def post(self, request):
        """Handle POST request for user login."""
        # 1. Validate that email and password are provided
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. Authenticate the user
        # authenticate() checks: does this email/password combo match a user in the DB?
        # It HASHES the provided password and compares with the stored hash
        # Returns User object if valid, None if invalid
        user = authenticate(
            request,
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password'],
        )

        if not user:
            # Authentication failed — wrong email or password
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED,  # 401 = not authenticated
            )

        # 3. Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        # 4. Return user data and tokens
        return Response({
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
            },
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            'message': 'Login successful',
        })


class LogoutView(APIView):
    """Log out the user by blacklisting their refresh token.
    
    POST /api/v1/auth/logout/
    
    Request:
      {"refresh": "eyJ..."}   ← the refresh token to invalidate
    
    WHY BLACKLIST?
      JWT tokens are STATELESS — the server doesn't track active sessions.
      To "log out", we add the refresh token to a BLACKLIST table.
      When someone tries to use a blacklisted token, it's rejected.
      The access token will simply expire after 30 minutes.
    """
    permission_classes = [IsAuthenticated]  # Must be logged in to log out

    def post(self, request):
        """Handle POST request for logout."""
        try:
            # Get the refresh token from the request body
            refresh_token = request.data.get('refresh')

            if refresh_token:
                # Create a RefreshToken object and blacklist it
                # This adds a record to the 'token_blacklist_outstandingtoken' table
                token = RefreshToken(refresh_token)
                token.blacklist()  # Mark as invalid — can't be used for refresh anymore

            return Response({'message': 'Logged out successfully'})

        except TokenError:
            # Token is already blacklisted or invalid — still consider it a successful logout
            return Response({'message': 'Logged out successfully'})


class ChangePasswordView(APIView):
    """Change password for the authenticated user.
    
    POST /api/v1/auth/change-password/
    
    Request:
      {"old_password": "OldP@ss123", "new_password": "NewP@ss456"}
    
    SECURITY:
      - Requires the OLD password (prevents session hijacking password changes)
      - New password must pass Django's validators
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Handle POST request for password change."""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user  # Current authenticated user (from JWT token)

        # check_password() hashes the old_password and compares with stored hash
        # Returns True if it matches, False otherwise
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'old_password': 'Wrong password.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # set_password() HASHES the new password and updates the user record
        # IMPORTANT: Must call save() after set_password() to persist to database
        user.set_password(serializer.validated_data['new_password'])
        user.save()

        return Response({'message': 'Password updated successfully'})


class TokenRefreshCustomView(TokenRefreshView):
    """Custom token refresh view (extends SimpleJWT's built-in view).
    
    POST /api/v1/auth/refresh/
    
    Request:
      {"refresh": "eyJ..."}   ← the current refresh token
    
    Response:
      {"access": "eyJ...", "refresh": "eyJ..."}   ← new tokens
    
    Because ROTATE_REFRESH_TOKENS=True in settings:
      - A NEW refresh token is issued (the old one is blacklisted)
      - This is more secure than reusing the same refresh token
    
    TokenRefreshView handles all the logic — we extend it in case we
    need to customize the behavior later (e.g., add user data to response).
    """
    pass  # Currently uses default behavior — extend later if needed
