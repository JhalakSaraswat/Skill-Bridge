
import smtplib
from email.message import EmailMessage

from app.core.config import settings


def _send_email(
    recipient_email: str,
    subject: str,
    body: str,
) -> None:
    """Send an email using the configured Gmail SMTP account."""

    if (
        not settings.SMTP_USERNAME
        or not settings.SMTP_APP_PASSWORD
        or not settings.SMTP_FROM_EMAIL
    ):
        raise RuntimeError(
            "Email service is not configured. "
            "Check SMTP settings in the backend .env file."
        )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient_email
    message.set_content(body)

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=20,
    ) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(
            settings.SMTP_USERNAME,
            settings.SMTP_APP_PASSWORD.replace(" ", ""),
        )
        server.send_message(message)


def send_verification_otp(
    recipient_email: str,
    otp: str,
) -> None:
    """Send an OTP to verify a SkillBridge email address."""

    body = f"""Hello,

Your SkillBridge email verification code is: {otp}

This code expires in {settings.OTP_EXPIRE_MINUTES} minutes.

If you did not request this code, you can ignore this email.

Thank you,
SkillBridge Team
"""

    _send_email(
        recipient_email=recipient_email,
        subject="Verify your SkillBridge email",
        body=body,
    )


def send_password_reset_otp(
    recipient_email: str,
    otp: str,
) -> None:
    """Send an OTP to reset a SkillBridge account password."""

    body = f"""Hello,

We received a request to reset your SkillBridge password.

Your password reset code is: {otp}

This code expires in {settings.OTP_EXPIRE_MINUTES} minutes.

If you did not request a password reset, ignore this email.
Your password will not change unless the code is used successfully.

Thank you,
SkillBridge Team
"""

    _send_email(
        recipient_email=recipient_email,
        subject="Reset your SkillBridge password",
        body=body,
    )
