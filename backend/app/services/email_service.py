import os
import smtplib
from email.message import EmailMessage

from app.core.config import settings


def _send_email(recipient_email: str, subject: str, body: str):
    # Development mode:
    # Do not send real email. Print the email content in the backend terminal.
    dev_mode = os.getenv("SKILLBRIDGE_DEV_EMAIL", "false").lower() == "true"

    if dev_mode:
        print("\n" + "=" * 60)
        print("SKILLBRIDGE DEVELOPMENT EMAIL")
        print("=" * 60)
        print(f"TO: {recipient_email}")
        print(f"SUBJECT: {subject}")
        print("-" * 60)
        print(body)
        print("=" * 60 + "\n")
        return

    if (
        not settings.SMTP_USERNAME
        or not settings.SMTP_APP_PASSWORD
        or not settings.SMTP_FROM_EMAIL
    ):
        raise RuntimeError(
            "Email service is not configured. "
            "Set SMTP_USERNAME, SMTP_APP_PASSWORD and SMTP_FROM_EMAIL."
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


def send_verification_otp(recipient_email: str, otp: str):
    subject = "SkillBridge Email Verification OTP"

    body = f"""
Hello,

Your SkillBridge email verification OTP is:

{otp}

This OTP is valid for a limited time.

If you did not request this verification, please ignore this email.

Regards,
SkillBridge Team
"""

    _send_email(
        recipient_email,
        subject,
        body,
    )


def send_password_reset_otp(recipient_email: str, otp: str):
    subject = "SkillBridge Password Reset OTP"

    body = f"""
Hello,

Your SkillBridge password reset OTP is:

{otp}

This OTP is valid for a limited time.

If you did not request a password reset, please ignore this email.

Regards,
SkillBridge Team
"""

    _send_email(
        recipient_email,
        subject,
        body,
    )