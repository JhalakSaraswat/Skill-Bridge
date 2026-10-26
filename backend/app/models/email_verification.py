
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class EmailVerification(Base):
    __tablename__ = "email_verifications"

    id = Column(Integer, primary_key=True, index=True)

    # One active OTP record per email address
    email = Column(String(150), unique=True, index=True, nullable=False)

    # Keyed hash of the OTP; never store the plain code
    otp_hash = Column(String(64), nullable=False)

    # Purpose prevents registration OTPs being used for password resets
    purpose = Column(
        String(30),
        nullable=False,
        default="registration",
        server_default="registration",
    )

    expires_at = Column(DateTime, nullable=False)
    attempts = Column(Integer, nullable=False, default=0)
    last_sent_at = Column(DateTime, nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
