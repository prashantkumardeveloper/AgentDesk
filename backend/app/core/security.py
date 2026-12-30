"""Security utilities: scrypt password hashing, signed HTTP-only sessions, RBAC, and rate limiting."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from typing import Any, Deque, Dict, Optional

from fastapi import HTTPException, Request, Response, status

from app.core.config import get_settings
from app.models.schemas import UserPublic, UserRole

SESSION_COOKIE_NAME = "agentdesk_session"


def hash_password(password: str) -> str:
    """Hash a password using scrypt with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"scrypt${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored scrypt hash in constant time."""
    try:
        scheme, salt_hex, key_hex = stored_hash.split("$", 2)
        if scheme != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(key_hex)
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=16384,
            r=8,
            p=1,
            dklen=32,
        )
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False


def hash_token(token: str) -> str:
    """Hash one-time tokens (reset/verification) before DB storage."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def sign_session_id(session_id: str) -> str:
    """Sign a session ID with HMAC-SHA256."""
    secret = get_settings().effective_auth_secret.encode("utf-8")
    sig = hmac.new(secret, session_id.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{session_id}.{sig}"


def verify_signed_session(cookie_value: str) -> Optional[str]:
    """Verify HMAC signature and return the raw session_id if valid."""
    if not cookie_value or "." not in cookie_value:
        return None
    session_id, sig = cookie_value.rsplit(".", 1)
    secret = get_settings().effective_auth_secret.encode("utf-8")
    expected_sig = hmac.new(secret, session_id.encode("utf-8"), hashlib.sha256).hexdigest()
    if hmac.compare_digest(sig, expected_sig):
        return session_id
    return None


def set_session_cookie(response: Response, session_id: str, remember_me: bool = False) -> None:
    """Attach HTTP-only session cookie with production-safe flags."""
    settings = get_settings()
    max_age = 30 * 24 * 3600 if remember_me else 24 * 3600
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=sign_session_id(session_id),
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=max_age,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    """Clear the HTTP-only session cookie."""
    settings = get_settings()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        path="/",
    )


class InMemoryRateLimiter:
    """Sliding-window rate limiter for auth and sensitive endpoints."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        q = self._buckets[key]
        while q and now - q[0] > window_seconds:
            q.popleft()
        if len(q) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please wait a few minutes before trying again.",
            )
        q.append(now)


rate_limiter = InMemoryRateLimiter()


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def get_optional_user(request: Request) -> Optional[UserPublic]:
    """Resolve authenticated user from HTTP-only session cookie, or None."""
    cookie_val = request.cookies.get(SESSION_COOKIE_NAME)
    if not cookie_val:
        return None
    session_id = verify_signed_session(cookie_val)
    if not session_id:
        return None

    svc = await _get_services(request)
    repo = svc["repo"]
    session = await repo.find_one("sessions", "session_id", session_id)
    if not session:
        return None

    expires_raw = session.get("expires_at")
    if expires_raw:
        try:
            expires_dt = datetime.fromisoformat(str(expires_raw).replace("Z", "+00:00"))
            if expires_dt.tzinfo is None:
                expires_dt = expires_dt.replace(tzinfo=timezone.utc)
            if expires_dt < datetime.now(timezone.utc):
                await repo.delete_many("sessions", {"session_id": session_id})
                return None
        except Exception:
            return None

    user_doc = await repo.find_one("users", "id", session.get("user_id"))
    if not user_doc:
        return None

    return UserPublic(
        id=user_doc["id"],
        name=user_doc["name"],
        email=user_doc["email"],
        role=UserRole(user_doc["role"]),
        customer_id=user_doc["customer_id"],
        email_verified=bool(user_doc.get("email_verified", False)),
        created_at=user_doc["created_at"],
    )


async def get_current_user(request: Request) -> UserPublic:
    """Require an authenticated user or raise HTTP 401."""
    user = await get_optional_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in to continue.",
        )
    return user


async def require_admin(request: Request) -> UserPublic:
    """Require an authenticated admin user or raise HTTP 403."""
    user = await get_current_user(request)
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )
    return user


async def _get_services(request: Request) -> Dict[str, Any]:
    if not hasattr(request.app.state, "services") or not request.app.state.services:
        await request.app.state.init_services()
    return request.app.state.services


def session_expiry(remember_me: bool) -> datetime:
    days = 30 if remember_me else 1
    return datetime.now(timezone.utc) + timedelta(days=days)
