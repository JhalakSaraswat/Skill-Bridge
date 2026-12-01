
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
    decode_access_token,
)
from app.models import (
    User,
    StudentProfile,
    CompanyProfile,
    FacultyProfile,
    EmailVerification,
)
from app.schemas.auth import (
    RegisterRequest,
    TokenResponse,
    UserResponse,
    RegistrationResponse,
    VerifyEmailRequest,
    EmailOTPRequest,
)
from app.services.email_service import (
    send_verification_otp,
    send_password_reset_otp,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
security = HTTPBearer()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirmRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")
    new_password: str = Field(min_length=8, max_length=128)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def user_to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        is_verified=user.is_verified,
    )


def make_otp_hash(email: str, otp: str) -> str:
    message = f"{email}:{otp}".encode("utf-8")
    return hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()


def issue_access_token(user: User) -> TokenResponse:
    token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role,
            "email": user.email,
        },
        expires_delta=timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=user_to_response(user),
    )


def send_new_otp(
    email: str,
    db: Session,
    existing_record: EmailVerification | None = None,
    purpose: str = "registration",
) -> None:
    """Store a hashed OTP and send the appropriate email."""

    otp = f"{secrets.randbelow(1_000_000):06d}"
    now = datetime.utcnow()

    if existing_record is None:
        record = EmailVerification(
            email=email,
            otp_hash=make_otp_hash(email, otp),
            purpose=purpose,
            expires_at=now + timedelta(
                minutes=settings.OTP_EXPIRE_MINUTES
            ),
            attempts=0,
            last_sent_at=now,
        )
        db.add(record)
    else:
        existing_record.otp_hash = make_otp_hash(email, otp)
        existing_record.purpose = purpose
        existing_record.expires_at = now + timedelta(
            minutes=settings.OTP_EXPIRE_MINUTES
        )
        existing_record.attempts = 0
        existing_record.last_sent_at = now

    db.commit()

    # Never log or return the actual OTP.
    if purpose == "password_reset":
        send_password_reset_otp(email, otp)
    else:
        send_verification_otp(email, otp)


def create_user_profiles(
    user: User,
    data: RegisterRequest,
    db: Session,
) -> None:
    """Create the profile corresponding to the registered role."""

    if user.role == "student":
        db.add(
            StudentProfile(
                user_id=user.id,
                college_name=data.college_name,
                department=data.department,
                year_of_study=data.year_of_study,
                graduation_year=data.graduation_year,
                cgpa=data.cgpa,
                preferred_role=data.preferred_role,
                preferred_location=data.preferred_location,
                bio=None,
                linkedin_url=data.linkedin_url,
                github_url=data.github_url,
                portfolio_url=None,
                resume_url=None,
                profile_completion_percentage=0,
                profile_visibility="visible_after_application_only",
                allow_company_contact=False,
                allow_resume_view=True,
                allow_academic_details_view=True,
            )
        )

    elif user.role == "company":
        db.add(
            CompanyProfile(
                user_id=user.id,
                company_name=data.company_name,
                company_website=data.company_website,
                company_description=data.company_description,
                industry=data.industry,
                company_size=data.company_size,
                headquarters_location=data.headquarters_location,
                linkedin_url=data.linkedin_url,
                github_url=data.github_url,
                is_verified=False,
                logo_url=None,
            )
        )

    elif user.role == "faculty":
        db.add(
            FacultyProfile(
                user_id=user.id,
                college_name=data.college_name,
                department=data.department,
                designation=data.designation,
                linkedin_url=data.linkedin_url,
                github_url=data.github_url,
            )
        )


@router.post(
    "/register",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))
    role = data.role.strip().lower()

    if role not in {"student", "company", "faculty"}:
        raise HTTPException(
            status_code=403,
            detail=(
                "Public registration supports student, company, "
                "and faculty only."
            ),
        )

    if not email.endswith("@gmail.com"):
        raise HTTPException(
            status_code=400,
            detail="Please use a Gmail address ending with @gmail.com.",
        )

    existing_user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail=(
                "An account with this Gmail address already exists. "
                "If it is unverified, request a new code."
            ),
        )

    user = User(
        full_name=data.full_name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role=role,
        is_active=True,
        is_verified=False,
    )

    try:
        db.add(user)
        db.flush()

        create_user_profiles(user, data, db)

        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create the account.",
        )

    try:
        send_new_otp(
            email,
            db,
            purpose="registration",
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail=(
                "Your account was created but the verification email "
                "could not be sent. Please request a new code."
            ),
        )

    return RegistrationResponse(
        message="Verification code sent. Check your email.",
        email=email,
    )


@router.post(
    "/verify-email",
    response_model=TokenResponse,
)
def verify_email(
    data: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or OTP.",
        )

    if user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="This email is already verified.",
        )

    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == email)
        .first()
    )

    if not record or record.purpose != "registration":
        raise HTTPException(
            status_code=400,
            detail=(
                "No active verification code. "
                "Please request a new one."
            ),
        )

    now = datetime.utcnow()
    expires_at = record.expires_at

    if expires_at.tzinfo is not None:
        expires_at = expires_at.replace(tzinfo=None)

    if now >= expires_at:
        db.delete(record)
        db.commit()

        raise HTTPException(
            status_code=400,
            detail=(
                "Your verification code has expired. "
                "Request a new one."
            ),
        )

    if record.attempts >= settings.OTP_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Request a new code.",
        )

    submitted_hash = make_otp_hash(email, data.otp)

    if not hmac.compare_digest(record.otp_hash, submitted_hash):
        record.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Invalid email or OTP.",
        )

    user.is_verified = True

    db.delete(record)
    db.commit()
    db.refresh(user)

    return issue_access_token(user)


@router.post(
    "/resend-verification",
    response_model=RegistrationResponse,
)
def resend_verification(
    data: EmailOTPRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    generic_response = RegistrationResponse(
        message=(
            "If the account exists and needs verification, "
            "a code will be sent."
        ),
        email=email,
    )

    if not user or user.is_verified or not user.is_active:
        return generic_response

    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == email)
        .first()
    )

    now = datetime.utcnow()

    if record and record.purpose == "registration":
        last_sent = record.last_sent_at

        if last_sent.tzinfo is not None:
            last_sent = last_sent.replace(tzinfo=None)

        elapsed = (now - last_sent).total_seconds()

        if elapsed < settings.OTP_RESEND_COOLDOWN_SECONDS:
            wait_seconds = max(
                1,
                int(
                    settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed
                ),
            )

            raise HTTPException(
                status_code=429,
                detail=(
                    f"Please wait {wait_seconds} seconds "
                    "before requesting another code."
                ),
            )

    # A password-reset OTP must never be reused for registration.
    if record and record.purpose != "registration":
        record = None

    try:
        send_new_otp(
            email,
            db,
            existing_record=record,
            purpose="registration",
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail=(
                "Could not send the verification email. "
                "Please try again later."
            ),
        )

    return generic_response


@router.post(
    "/request-password-reset",
    response_model=RegistrationResponse,
)
def request_password_reset(
    data: PasswordResetRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))

    generic_response = RegistrationResponse(
        message=(
            "If a verified, active account exists for this email, "
            "a password reset code will be sent."
        ),
        email=email,
    )

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    # Do not disclose whether an account exists, is verified, or active.
    if not user or not user.is_active or not user.is_verified:
        return generic_response

    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == email)
        .first()
    )

    now = datetime.utcnow()

    if record:
        last_sent = record.last_sent_at

        if last_sent.tzinfo is not None:
            last_sent = last_sent.replace(tzinfo=None)

        elapsed = (now - last_sent).total_seconds()

        if elapsed < settings.OTP_RESEND_COOLDOWN_SECONDS:
            wait_seconds = max(
                1,
                int(
                    settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed
                ),
            )

            raise HTTPException(
                status_code=429,
                detail=(
                    f"Please wait {wait_seconds} seconds "
                    "before requesting another code."
                ),
            )

    try:
        send_new_otp(
            email,
            db,
            existing_record=record,
            purpose="password_reset",
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail=(
                "Could not send the reset email. "
                "Please try again later."
            ),
        )

    return generic_response


@router.post(
    "/reset-password",
    response_model=RegistrationResponse,
)
def reset_password(
    data: PasswordResetConfirmRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if not user or not user.is_active or not user.is_verified:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid or expired reset code. "
                "Request a new code."
            ),
        )

    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.email == email)
        .first()
    )

    if not record or record.purpose != "password_reset":
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid or expired reset code. "
                "Request a new code."
            ),
        )

    now = datetime.utcnow()
    expires_at = record.expires_at

    if expires_at.tzinfo is not None:
        expires_at = expires_at.replace(tzinfo=None)

    if now >= expires_at:
        db.delete(record)
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="The reset code has expired. Request a new one.",
        )

    if record.attempts >= settings.OTP_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Request a new code.",
        )

    submitted_hash = make_otp_hash(email, data.otp)

    if not hmac.compare_digest(record.otp_hash, submitted_hash):
        record.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid or expired reset code. "
                "Request a new code."
            ),
        )

    if not any(char.islower() for char in data.new_password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain a lowercase letter.",
        )

    if not any(char.isupper() for char in data.new_password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain an uppercase letter.",
        )

    if not any(char.isdigit() for char in data.new_password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain a number.",
        )

    if not any(not char.isalnum() for char in data.new_password):
        raise HTTPException(
            status_code=422,
            detail="Password must contain a special character.",
        )

    user.password_hash = hash_password(data.new_password)

    db.delete(record)
    db.commit()

    return RegistrationResponse(
        message="Password reset successful. You can now log in.",
        email=email,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    email = normalize_email(str(data.email))

    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if not user or not verify_password(
        data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account has been disabled.",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in.",
        )

    return issue_access_token(user)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_current_user_info(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    payload = decode_access_token(credentials.credentials)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
        )

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token.",
        )

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account no longer exists.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account has been disabled.",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email first.",
        )

    return user_to_response(user)
