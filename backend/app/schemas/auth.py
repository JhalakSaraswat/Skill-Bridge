
from typing import Optional
from urllib.parse import urlparse

from pydantic import (
    BaseModel,
    EmailStr,
    field_validator,
    model_validator,
)


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: str = "student"

    # Student fields
    college_name: Optional[str] = None
    department: Optional[str] = None
    year_of_study: Optional[int] = None
    graduation_year: Optional[int] = None
    cgpa: Optional[float] = None
    preferred_role: Optional[str] = None
    preferred_location: Optional[str] = None

    # Company fields
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    headquarters_location: Optional[str] = None

    # Faculty fields
    designation: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not 2 <= len(value) <= 100:
            raise ValueError(
                "Name must contain between 2 and 100 characters."
            )
        return value

    @field_validator("email")
    @classmethod
    def validate_gmail(cls, value: EmailStr) -> str:
        email = str(value).strip().lower()
        if not email.endswith("@gmail.com"):
            raise ValueError(
                "Please use a Gmail address ending with @gmail.com."
            )
        return email

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if (
            len(value) < 8
            or not any(c.isupper() for c in value)
            or not any(c.islower() for c in value)
            or not any(c.isdigit() for c in value)
            or not any(not c.isalnum() for c in value)
        ):
            raise ValueError(
                "Password must contain at least 8 characters, "
                "including uppercase, lowercase, a number, "
                "and a special character."
            )
        return value

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        role = value.strip().lower()
        if role not in {"student", "company", "faculty"}:
            raise ValueError(
                "Role must be student, company, or faculty."
            )
        return role

    @field_validator(
        "college_name",
        "company_name",
        "company_website",
        "headquarters_location",
        mode="before",
    )
    @classmethod
    def normalize_required_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @model_validator(mode="after")
    def validate_role_fields(self):
        if self.role == "company":
            required_fields = {
                "Company name": self.company_name,
                "Company website": self.company_website,
                "Company location": self.headquarters_location,
            }

            missing = [
                field
                for field, value in required_fields.items()
                if not value
            ]

            if missing:
                raise ValueError(
                    "The following fields are required for company "
                    "registration: " + ", ".join(missing) + "."
                )

            parsed_url = urlparse(self.company_website)

            if (
                parsed_url.scheme not in {"http", "https"}
                or not parsed_url.hostname
                or "." not in parsed_url.hostname
                or any(char.isspace() for char in self.company_website)
            ):
                raise ValueError(
                    "Enter a valid company website beginning with "
                    "https:// or http://."
                )

        if self.role in {"student", "faculty"} and not self.college_name:
            raise ValueError(
                "College or institution name is required."
            )

        return self

    @field_validator("cgpa")
    @classmethod
    def validate_cgpa(
        cls, value: Optional[float]
    ) -> Optional[float]:
        if value is not None and not 0 <= value <= 10:
            raise ValueError("CGPA must be between 0 and 10.")
        return value

    @field_validator("year_of_study")
    @classmethod
    def validate_year(
        cls, value: Optional[int]
    ) -> Optional[int]:
        if value is not None and not 1 <= value <= 6:
            raise ValueError("Year of study must be between 1 and 6.")
        return value

    @field_validator("graduation_year")
    @classmethod
    def validate_graduation_year(
        cls, value: Optional[int]
    ) -> Optional[int]:
        if value is not None and not 2000 <= value <= 2100:
            raise ValueError("Please enter a valid graduation year.")
        return value


class EmailOTPRequest(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_gmail(cls, value: EmailStr) -> str:
        email = str(value).strip().lower()
        if not email.endswith("@gmail.com"):
            raise ValueError("Please use a valid Gmail address.")
        return email


class VerifyEmailRequest(EmailOTPRequest):
    otp: str

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, value: str) -> str:
        value = value.strip()
        if len(value) != 6 or not value.isdigit():
            raise ValueError("OTP must be exactly 6 digits.")
        return value


class RegistrationResponse(BaseModel):
    message: str
    email: EmailStr


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    is_verified: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
