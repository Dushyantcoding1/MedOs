import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token
from app.database.session import get_db
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.audit_log import AuditLog
from app.schemas.auth import (
    UserCreate, UserResponse, Token,
    ForgotPasswordRequest, ResetPasswordRequest,
    VerifyEmailRequest, ChangePasswordRequest, MessageResponse
)
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user (Patient, Doctor, Nurse, Admin, Lab Technician)."""
    stmt = select(User).where(User.email == user_in.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

    verify_token = secrets.token_urlsafe(32)
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        role=user_in.role,
        phone=user_in.phone,
        is_active=True,
        is_verified=False,
        email_verify_token=verify_token,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Auto-create Patient profile if registering as patient
    if user.role == UserRole.patient:
        name_parts = (user.full_name or "").split(" ", 1)
        first_name = name_parts[0] if name_parts else "Patient"
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        patient = Patient(user_id=user.id, first_name=first_name, last_name=last_name)
        db.add(patient)
        await db.commit()

    # In production: send email with verify_token. Logged here for dev.
    print(f"[EMAIL] Verification token for {user.email}: {verify_token}")
    return user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """OAuth2 compatible token login — returns access + refresh tokens."""
    stmt = select(User).where(User.email == form_data.username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account",
        )

    # Audit log: login event
    log = AuditLog(user_id=user.id, action="USER_LOGIN", resource="auth", details={"email": user.email})
    db.add(log)
    await db.commit()

    token_data = {"sub": str(user.id), "role": user.role.value}
    return Token(
        access_token=create_access_token(data=token_data),
        refresh_token=create_refresh_token(data=token_data),
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Get profile of currently authenticated user."""
    return current_user


@router.post("/refresh", response_model=Token)
async def refresh_token(token_str: str, db: AsyncSession = Depends(get_db)):
    """Refresh access token using a valid refresh token."""
    payload = decode_token(token_str)
    if not payload or not payload.get("sub"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    stmt = select(User).where(User.id == int(payload["sub"]))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or inactive user")

    token_data = {"sub": str(user.id), "role": user.role.value}
    return Token(
        access_token=create_access_token(data=token_data),
        refresh_token=create_refresh_token(data=token_data),
        token_type="bearer"
    )


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(req: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Request a password reset token (token logged to console in dev; emailed in production)."""
    stmt = select(User).where(User.email == req.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    # Always return 200 to prevent email enumeration attacks
    if user:
        reset_token = secrets.token_urlsafe(32)
        user.password_reset_token = reset_token
        db.add(user)
        await db.commit()
        # In production: send reset email. Logged here for dev.
        print(f"[EMAIL] Password reset token for {user.email}: {reset_token}")

    return MessageResponse(message="If that email is registered, a password reset link has been sent.")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(req: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password using token from forgot-password flow."""
    if not req.token or len(req.token) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")

    stmt = select(User).where(User.password_reset_token == req.token)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token")

    user.hashed_password = get_password_hash(req.new_password)
    user.password_reset_token = None  # Invalidate token after use
    db.add(user)

    log = AuditLog(user_id=user.id, action="PASSWORD_RESET", resource="auth", details={"email": user.email})
    db.add(log)
    await db.commit()

    return MessageResponse(message="Password has been reset successfully. Please login with your new password.")


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(req: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    """Verify user email address using the token sent during registration."""
    stmt = select(User).where(User.email_verify_token == req.token)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired verification token")

    user.is_verified = True
    user.email_verify_token = None
    db.add(user)

    log = AuditLog(user_id=user.id, action="EMAIL_VERIFIED", resource="auth", details={"email": user.email})
    db.add(log)
    await db.commit()

    return MessageResponse(message="Email verified successfully. Your account is now fully active.")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    req: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change password for currently authenticated user."""
    if not verify_password(req.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")

    current_user.hashed_password = get_password_hash(req.new_password)
    db.add(current_user)

    log = AuditLog(user_id=current_user.id, action="PASSWORD_CHANGED", resource="auth", details={"email": current_user.email})
    db.add(log)
    await db.commit()

    return MessageResponse(message="Password changed successfully.")


@router.get("/activity-log")
async def get_activity_log(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get recent activity log entries for the current user."""
    stmt = (
        select(AuditLog)
        .where(AuditLog.user_id == current_user.id)
        .order_by(AuditLog.id.desc())
        .limit(50)
    )
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return [
        {
            "id": log.id,
            "action": log.action,
            "resource": log.resource,
            "details": log.details,
            "ip_address": log.ip_address,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]
