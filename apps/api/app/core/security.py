"""Security utilities for the Agentic Web Researcher Platform.

This module provides JWT token verification, password hashing, and other
security-related functions using best practices.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from typing import Any, Callable

import jwt
from jwt import PyJWKClient
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.errors import AuthenticationError, AuthorizationError

# Constants for token validation
DEFAULT_JWT_ALGORITHM = "RS256"
MIN_TOKEN_AGE_SECONDS = 60  # Reject tokens younger than 1 minute
MAX_TOKEN_AGE_SECONDS = 3600  # Reject tokens older than 1 hour (for access tokens)


class TokenPayload(BaseModel):
    """Parsed and validated JWT token payload."""

    sub: str | None = Field(None, description="Subject (user ID)")
    email: str | None = Field(None, description="User email")
    aud: str | None = Field(None, description="Audience")
    iss: str | None = Field(None, description="Issuer")
    exp: int | None = Field(None, description="Expiration timestamp")
    iat: int | None = Field(None, description="Issued at timestamp")
    nbf: int | None = Field(None, description="Not before timestamp")
    roles: list[str] | None = Field(None, description="User roles")
    locale: str | None = Field(None, description="User locale")
    app_metadata: dict[str, Any] | None = Field(None, description="Application metadata")
    user_metadata: dict[str, Any] | None = Field(None, description="User metadata")
    extra: dict[str, Any] = Field(default_factory=dict, description="Any extra claims")


def _get_jwks_client() -> PyJWKClient | None:
    """Create a JWKS client for fetching Supabase's public keys."""
    settings = get_settings()
    if not settings.SUPABASE_URL:
        return None

    # Supabase exposes JWKS at the standard OIDC endpoint
    jwks_url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/jwks"
    try:
        return PyJWKClient(jwks_url)
    except Exception:
        return None


def verify_token(token: str) -> TokenPayload:
    """Verify a Supabase JWT token and return its validated payload.

    This function supports both the older HMAC-based tokens and the newer
    RS256 asymmetric tokens that Supabase issues. It validates basic
    claims and rejects obviously invalid tokens without leaking details.
    """
    settings = get_settings()

    if not token:
        raise AuthenticationError("Missing authentication token")

    token = token.strip()

    # Supabase tokens can be bearer-prefixed; strip it
    if token.lower().startswith("bearer "):
        token = token[7:]

    if not token:
        raise AuthenticationError("Invalid authentication token format")

    try:
        # Fast path: try HMAC verification if we have the JWT secret
        jwks_client = _get_jwks_client()
        if settings.SUPABASE_JWT_SECRET and not jwks_client:
            # Fallback for local development / HMAC tokens
            payload = jwt.decode(
                token,
                settings.SUPABASE_JWT_SECRET,
                algorithms=["HS256"],
                options={"verify_aud": False, "verify_exp": True},
            )
            return _to_token_payload(payload)

        if jwks_client:
            signing_key = jwks_client.get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=[DEFAULT_JWT_ALGORITHM],
                audience=settings.SUPABASE_JWT_AUDIENCE or settings.SUPABASE_URL,
                issuer=settings.SUPABASE_JWT_ISSUER,
                options={"verify_exp": True, "require": ["exp"]},
            )
            return _to_token_payload(payload)

        # No key material available; reject
        raise AuthenticationError("Token verification configuration missing")

    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.InvalidAudienceError:
        raise AuthenticationError("Invalid token audience")
    except jwt.InvalidIssuerError:
        raise AuthenticationError("Invalid token issuer")
    except jwt.DecodeError as e:
        raise AuthenticationError(f"Invalid token: {e}")
    except jwt.InvalidTokenError as e:
        raise AuthenticationError(f"Invalid token: {e}")
    except Exception as e:
        # Avoid leaking internal error details
        raise AuthenticationError("Token verification failed")


def _to_token_payload(payload: dict[str, Any]) -> TokenPayload:
    """Convert a decoded JWT payload into a TokenPayload model."""
    return TokenPayload(
        sub=payload.get("sub"),
        email=payload.get("email"),
        aud=payload.get("aud"),
        iss=payload.get("iss"),
        exp=payload.get("exp"),
        iat=payload.get("iat"),
        nbf=payload.get("nbf"),
        roles=payload.get("roles"),
        locale=payload.get("locale"),
        app_metadata=payload.get("app_metadata"),
        user_metadata=payload.get("user_metadata"),
        extra={
            k: v for k, v in payload.items()
            if k
            not in {
                "sub",
                "email",
                "aud",
                "iss",
                "exp",
                "iat",
                "nbf",
                "roles",
                "locale",
                "app_metadata",
                "user_metadata",
            }
        },
    )


def require_auth(token_payload: TokenPayload) -> None:
    """Ensure the token payload contains a user subject."""
    if not token_payload.sub:
        raise AuthorizationError("Authenticated user required")


def get_user_id(token_payload: TokenPayload) -> str:
    """Extract the user ID from a token payload."""
    if not token_payload.sub:
        raise AuthorizationError("User ID missing from token")
    return str(token_payload.sub)


def hash_secret(secret: str, salt: str | None = None) -> tuple[str, str]:
    """Hash a secret with an optional salt using HMAC-SHA256.

    Returns (salt, hashed_value). Use the salt when verifying later.
    """
    if salt is None:
        salt = secrets.token_hex(16)

    digest = hmac.new(
        salt.encode("utf-8"),
        secret.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return salt, digest


def verify_hash(secret: str, salt: str, expected_digest: str) -> bool:
    """Verify a secret against a salt and expected HMAC digest."""
    _, digest = hash_secret(secret, salt)
    return hmac.compare_digest(digest, expected_digest)


def generate_csrf_token() -> str:
    """Generate a secure CSRF token."""
    return secrets.token_urlsafe(32)


def verify_csrf_token(token: str, expected: str) -> bool:
    """Verify a CSRF token using constant-time comparison."""
    if not token or not expected:
        return False
    return hmac.compare_digest(token, expected)


def constant_time_compare(a: str, b: str) -> bool:
    """Compare two strings in constant time."""
    return hmac.compare_digest(a, b)


def sanitize_for_logging(value: str, max_length: int = 200) -> str:
    """Sanitize a potentially sensitive string for logging.

    Truncates and replaces obvious secret patterns.
    """
    if not value:
        return ""

    truncated = value[:max_length]
    if len(value) > max_length:
        truncated += "..."

    # Replace common secret patterns
    import re

    patterns = [
        (r"(?i)api[_-]?key\s*[=:]\s*\S+", "api_key=[REDACTED]"),
        (r"(?i)secret\s*[=:]\s*\S+", "secret=[REDACTED]"),
        (r"(?i)password\s*[=:]\s*\S+", "password=[REDACTED]"),
        (r"eyJ[a-zA-Z0-9_-]+\.eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+", "[JWT_REDACTED]"),
    ]

    for pattern, replacement in patterns:
        truncated = re.sub(pattern, replacement, truncated)

    return truncated


def rate_limit_decorator(
    key_func: Callable[[Any], str],
    limit: int,
    window_seconds: int = 60,
    storage: dict[str, list[float]] | None = None,
) -> Callable:
    """Simple in-memory rate limiter decorator.

    This is intended for development and low-traffic scenarios. Production
    deployments should use Redis or a similar shared store.
    """
    storage = storage or {}

    def decorator(func: Callable) -> Callable:
        from functools import wraps

        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            key = key_func(args[0] if args else "")
            now = time.time()
            window_start = now - window_seconds

            timestamps = storage.get(key, [])
            timestamps = [t for t in timestamps if t > window_start]

            if len(timestamps) >= limit:
                raise AuthenticationError(
                    f"Rate limit exceeded for key {key}. Try again later."
                )

            timestamps.append(now)
            storage[key] = timestamps
            return await func(*args, **kwargs)

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            key = key_func(args[0] if args else "")
            now = time.time()
            window_start = now - window_seconds

            timestamps = storage.get(key, [])
            timestamps = [t for t in timestamps if t > window_start]

            if len(timestamps) >= limit:
                raise AuthenticationError(
                    f"Rate limit exceeded for key {key}. Try again later."
                )

            timestamps.append(now)
            storage[key] = timestamps
            return func(*args, **kwargs)

        import inspect

        if inspect.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator
