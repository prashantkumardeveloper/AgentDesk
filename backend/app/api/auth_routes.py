"""Authentication, session management, password reset, email verification, and admin user routes."""

from __future__ import annotations

import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.core.config import get_settings
from app.core.logging import logger
from app.core.security import (
    SESSION_COOKIE_NAME,
    clear_session_cookie,
    client_ip,
    get_current_user,
    hash_password,
    hash_token,
    rate_limiter,
    require_admin,
    session_expiry,
    set_session_cookie,
    verify_password,
    verify_signed_session,
)
from app.models.schemas import (
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserPublic,
    UserRole,
    UserRoleUpdateRequest,
    VerifyEmailRequest,
    utc_now,
)

auth_router = APIRouter(prefix="/api", tags=["Authentication & Users"])

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


async def _services(request: Request) -> Dict[str, Any]:
    if not hasattr(request.app.state, "services") or not request.app.state.services:
        await request.app.state.init_services()
    return request.app.state.services


def _to_public(doc: Dict[str, Any]) -> UserPublic:
    return UserPublic(
        id=doc["id"],
        name=doc["name"],
        email=doc["email"],
        role=UserRole(doc["role"]),
        customer_id=doc["customer_id"],
        email_verified=bool(doc.get("email_verified", False)),
        created_at=doc["created_at"],
    )


@auth_router.post(
    "/auth/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
async def register(payload: RegisterRequest, request: Request, response: Response) -> AuthResponse:
    rate_limiter.check(f"register:{client_ip(request)}", max_requests=10, window_seconds=300)

    email = payload.email.strip().lower()
    name = payload.name.strip()
    if not EMAIL_REGEX.match(email):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    if payload.password != payload.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")
    if len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")

    repo = (await _services(request))["repo"]
    existing = await repo.find_one("users", "email", email)
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    settings = get_settings()
    assigned_role = UserRole.ADMIN if email in settings.admin_email_set else UserRole.CUSTOMER
    now = utc_now()
    user_id = f"USR-{uuid.uuid4().hex[:8].upper()}"
    customer_id = f"CUST-{uuid.uuid4().hex[:6].upper()}"

    user_doc = {
        "id": user_id,
        "name": name,
        "email": email,
        "password_hash": hash_password(payload.password),
        "role": assigned_role.value,
        "customer_id": customer_id,
        "email_verified": False,
        "created_at": now,
        "updated_at": now,
    }
    await repo.insert_one("users", user_doc)

    # Create matching customer profile so Billing/Technical tools work for new users
    customer_doc = {
        "customer_id": customer_id,
        "name": name,
        "email": email,
        "company": "AgentDesk Workspace",
        "plan": "Starter Plan",
        "subscription_status": "active",
        "billing_cycle": "monthly",
        "mrr": 29.0,
        "next_billing_date": "2027-01-30",
        "account_health": "healthy",
        "recent_error": None,
    }
    await repo.insert_one("customers", customer_doc)

    # Create email verification token
    raw_verify_token = secrets.token_urlsafe(24)
    await repo.insert_one(
        "email_verifications",
        {
            "token_hash": hash_token(raw_verify_token),
            "user_id": user_id,
            "email": email,
            "expires_at": now + timedelta(hours=24),
            "used": False,
        },
    )

    # Create HTTP-only session
    session_id = secrets.token_urlsafe(32)
    await repo.insert_one(
        "sessions",
        {
            "session_id": session_id,
            "user_id": user_id,
            "role": assigned_role.value,
            "remember_me": True,
            "created_at": now,
            "expires_at": session_expiry(True),
        },
    )
    set_session_cookie(response, session_id, user_doc, remember_me=True)
    logger.info("Registered new user %s (role=%s)", user_id, assigned_role.value)

    return AuthResponse(
        user=_to_public(user_doc),
        message="Account created successfully. You are now signed in.",
        verification_token_preview=raw_verify_token,
    )


@auth_router.post("/auth/login", response_model=AuthResponse, summary="Sign in with email and password")
async def login(payload: LoginRequest, request: Request, response: Response) -> AuthResponse:
    email = payload.email.strip().lower()
    rate_limiter.check(f"login:{client_ip(request)}:{email}", max_requests=10, window_seconds=300)

    repo = (await _services(request))["repo"]
    user_doc = await repo.find_one("users", "email", email)
    if not user_doc or not verify_password(payload.password, user_doc.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    now = utc_now()
    session_id = secrets.token_urlsafe(32)
    await repo.insert_one(
        "sessions",
        {
            "session_id": session_id,
            "user_id": user_doc["id"],
            "role": user_doc["role"],
            "remember_me": payload.remember_me,
            "created_at": now,
            "expires_at": session_expiry(payload.remember_me),
        },
    )
    set_session_cookie(response, session_id, user_doc, remember_me=payload.remember_me)
    logger.info("User %s signed in", user_doc["id"])

    return AuthResponse(
        user=_to_public(user_doc),
        message="Signed in successfully.",
    )


@auth_router.post("/auth/logout", summary="Sign out and invalidate server session")
async def logout(request: Request, response: Response) -> Dict[str, Any]:
    cookie_val = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_val:
        claims = verify_signed_session(cookie_val)
        if claims and claims.get("sid"):
            repo = (await _services(request))["repo"]
            await repo.delete_many("sessions", {"session_id": claims["sid"]})
    clear_session_cookie(response)
    return {"logged_out": True}


@auth_router.get("/auth/me", response_model=UserPublic, summary="Get current authenticated user")
async def me(user: UserPublic = Depends(get_current_user)) -> UserPublic:
    return user


@auth_router.post("/auth/forgot-password", summary="Request a password reset token")
async def forgot_password(payload: ForgotPasswordRequest, request: Request) -> Dict[str, Any]:
    rate_limiter.check(f"forgot:{client_ip(request)}", max_requests=5, window_seconds=300)
    email = payload.email.strip().lower()
    repo = (await _services(request))["repo"]
    user_doc = await repo.find_one("users", "email", email)

    # Always return a generic message to avoid user enumeration; only emit preview token when user exists
    if not user_doc:
        return {
            "accepted": True,
            "message": "If an account exists for that email, a password reset token has been generated.",
        }

    raw_token = secrets.token_urlsafe(24)
    await repo.insert_one(
        "password_resets",
        {
            "token_hash": hash_token(raw_token),
            "user_id": user_doc["id"],
            "expires_at": utc_now() + timedelta(minutes=15),
            "used": False,
        },
    )
    return {
        "accepted": True,
        "message": "SMTP email delivery is not configured in this environment. Use the single-use reset token below (valid for 15 minutes).",
        "reset_token_preview": raw_token,
    }


@auth_router.post("/auth/reset-password", summary="Reset password using a single-use token")
async def reset_password(payload: ResetPasswordRequest, request: Request) -> Dict[str, Any]:
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")

    repo = (await _services(request))["repo"]
    token_hash = hash_token(payload.token.strip())
    record = await repo.find_one("password_resets", "token_hash", token_hash)
    if not record or record.get("used"):
        raise HTTPException(status_code=400, detail="Invalid or already-used password reset token.")

    expires_dt = datetime.fromisoformat(str(record["expires_at"]).replace("Z", "+00:00"))
    if expires_dt.tzinfo is None:
        expires_dt = expires_dt.replace(tzinfo=timezone.utc)
    if expires_dt < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Password reset token has expired.")

    await repo.update_one(
        "users",
        "id",
        record["user_id"],
        {"password_hash": hash_password(payload.new_password), "updated_at": utc_now()},
    )
    await repo.update_one("password_resets", "token_hash", token_hash, {"used": True})
    # Revoke all existing sessions for this user
    await repo.delete_many("sessions", {"user_id": record["user_id"]})
    return {"reset": True, "message": "Password updated successfully. Please sign in with your new password."}


@auth_router.post("/auth/verify-email", summary="Verify user email with verification token")
async def verify_email(payload: VerifyEmailRequest, request: Request) -> Dict[str, Any]:
    repo = (await _services(request))["repo"]
    token_hash = hash_token(payload.token.strip())
    record = await repo.find_one("email_verifications", "token_hash", token_hash)
    if not record or record.get("used"):
        raise HTTPException(status_code=400, detail="Invalid or already-used verification token.")

    await repo.update_one("users", "id", record["user_id"], {"email_verified": True, "updated_at": utc_now()})
    await repo.update_one("email_verifications", "token_hash", token_hash, {"used": True})
    return {"verified": True, "message": "Email verified successfully."}


@auth_router.get("/auth/google", summary="Google OAuth status / initiation")
async def google_oauth_status() -> Dict[str, Any]:
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Google OAuth is not configured yet. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in Vercel environment variables.",
        )
    return {
        "configured": True,
        "client_id": settings.google_client_id,
    }


# --- Admin User Management ---


@auth_router.get("/admin/users", response_model=List[UserPublic], summary="List all registered users (Admin only)")
async def list_users(request: Request, admin: UserPublic = Depends(require_admin)) -> List[UserPublic]:
    repo = (await _services(request))["repo"]
    docs = await repo.list_collection("users", sort_field="created_at", limit=200)
    return [_to_public(d) for d in docs]


@auth_router.patch("/admin/users/{user_id}/role", response_model=UserPublic, summary="Update a user's role (Admin only)")
async def update_user_role(
    user_id: str,
    payload: UserRoleUpdateRequest,
    request: Request,
    admin: UserPublic = Depends(require_admin),
) -> UserPublic:
    repo = (await _services(request))["repo"]
    updated = await repo.update_one(
        "users",
        "id",
        user_id,
        {"role": payload.role.value, "updated_at": utc_now()},
    )
    if not updated:
        raise HTTPException(status_code=404, detail="User not found.")
    return _to_public(updated)
