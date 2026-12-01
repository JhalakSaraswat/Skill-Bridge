from typing import Optional
from urllib.parse import urlparse
from pydantic import BaseModel, field_validator


def _validate_social_url(value: Optional[str], domain: str, label: str):
    if value is None:
        return value
    value = value.strip()
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower().removeprefix("www.")
    if (parsed.scheme not in {"http", "https"} or not host or "." not in host
            or any(ch.isspace() for ch in value)
            or not (host == domain or host.endswith("." + domain))):
        raise ValueError(f"Enter a valid {label} profile URL.")
    return value


class CompanyProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    headquarters_location: Optional[str] = None
    logo_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin(cls, value):
        return _validate_social_url(value, "linkedin.com", "LinkedIn")

    @field_validator("github_url")
    @classmethod
    def validate_github(cls, value):
        return _validate_social_url(value, "github.com", "GitHub")


class CompanyProfileResponse(BaseModel):
    id: int
    user_id: int
    company_name: str
    company_website: Optional[str]
    company_description: Optional[str]
    industry: Optional[str]
    company_size: Optional[str]
    headquarters_location: Optional[str]
    is_verified: bool
    logo_url: Optional[str]
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None

    class Config:
        from_attributes = True
