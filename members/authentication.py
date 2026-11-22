
import os
import uuid

import jwt
from jwt import PyJWKClient
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import VisitorProfile


SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")

SUPABASE_ISSUER = f"{SUPABASE_URL}/auth/v1"

SUPABASE_JWKS_URL = (
    f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json"
)

# Supabase's current signing algorithm is ES256.
SUPABASE_JWKS_CLIENT = (
    PyJWKClient(SUPABASE_JWKS_URL)
    if SUPABASE_URL
    else None
)


class SupabaseAuthenticatedUser:
    """
    Represents a user authenticated by Supabase.
    """

    def __init__(self, user_id, email, profile, claims):
        self.id = user_id
        self.email = email
        self.profile = profile
        self.claims = claims

        self.role = profile.role if profile else None

        self.is_authenticated = True
        self.is_anonymous = False


class SupabaseJWTAuthentication(BaseAuthentication):

    def authenticate(self, request):

        authorization = request.headers.get("Authorization")

        # Allow requests without a token to continue
        # to the configured permission checks.
        if not authorization:
            return None

        parts = authorization.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise AuthenticationFailed(
                "Invalid Authorization header."
            )

        token = parts[1]

        if not SUPABASE_JWKS_CLIENT:
            raise AuthenticationFailed(
                "Supabase authentication is not configured."
            )

        try:
            # Check the JWT signing algorithm.
            header = jwt.get_unverified_header(token)

            if header.get("alg") != "ES256":
                raise AuthenticationFailed(
                    "Unsupported JWT signing algorithm."
                )

            # Retrieve the matching public signing key.
            signing_key = (
                SUPABASE_JWKS_CLIENT
                .get_signing_key_from_jwt(token)
                .key
            )

            # Verify signature and token claims.
            claims = jwt.decode(
                token,
                signing_key,
                algorithms=["ES256"],
                audience="authenticated",
                issuer=SUPABASE_ISSUER,
                options={
                    "require": [
                        "exp",
                        "iss",
                        "aud",
                        "sub",
                    ]
                },
            )

            # Supabase user IDs are UUIDs.
            user_id = uuid.UUID(claims["sub"])

            # Find the corresponding application profile.
            profile = VisitorProfile.objects.filter(
                supabase_uid=user_id
            ).first()

            user = SupabaseAuthenticatedUser(
                user_id=user_id,
                email=claims.get("email"),
                profile=profile,
                claims=claims,
            )

            return (user, token)

        except AuthenticationFailed:
            raise

        except Exception:
            raise AuthenticationFailed(
                "Invalid or expired Supabase access token."
            )

    def authenticate_header(self, request):
        return "Bearer"
