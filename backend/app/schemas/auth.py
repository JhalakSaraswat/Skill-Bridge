
from typing import Optional
from urllib.parse import urlparse

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class RegisterRequest(BaseModel):
    # Common required fields
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)
    role: str = "student"

    # Mandatory professional links for every role
    linkedin_url: str
    github_url: str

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
                "Full name must contain between 2 and 100 characters."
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
        "linkedin_url",
        "github_url",
        mode="before",
    )
    @classmethod
    def normalize_required_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None

        return value

    @staticmethod
    def validate_website_url(value: str, website_name: str) -> str:
        parsed = urlparse(value)

        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or "." not in parsed.hostname
            or any(char.isspace() for char in value)
        ):
            raise ValueError(
                f"Enter a valid {website_name} URL beginning with "
                "https:// or http://."
            )

        return value

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin(cls, value: str) -> str:
        value = cls.validate_website_url(value, "LinkedIn")

        hostname = (urlparse(value).hostname or "").lower()

        if hostname != "linkedin.com" and not hostname.endswith(".linkedin.com"):
            raise ValueError(
                "Please enter a valid LinkedIn profile URL."
            )

        return value

    @field_validator("github_url")
    @classmethod
    def validate_github(cls, value: str) -> str:
        value = cls.validate_website_url(value, "GitHub")

        hostname = (urlparse(value).hostname or "").lower()

        if hostname != "github.com" and not hostname.endswith(".github.com"):
            raise ValueError(
                "Please enter a valid GitHub profile URL."
            )

        return value

    @model_validator(mode="after")
    def validate_registration(self):
        # Confirm password
        if self.password != self.confirm_password:
            raise ValueError("Password and confirm password do not match.")

        # Student requirements
        if self.role == "student":
            if not self.college_name:
                raise ValueError("College name is required.")

            if self.graduation_year is None:
                raise ValueError("Graduation year is required.")

            if not 2000 <= self.graduation_year <= 2100:
                raise ValueError("Please enter a valid graduation year.")

        # Faculty requirements
        if self.role == "faculty":
            if not self.college_name:
                raise ValueError(
                    "College or institution name is required."
                )

        # Company requirements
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
                    "The following fields are required: "
                    + ", ".join(missing)
                    + "."
                )

            self.company_website = self.validate_website_url(
                self.company_website,
                "company website",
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
