from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, field_validator, model_validator
from urllib.parse import urlparse


class StudentProfileUpdate(BaseModel):
    college_name: Optional[str] = None
    department: Optional[str] = None
    year_of_study: Optional[int] = None
    graduation_year: Optional[int] = None
    cgpa: Optional[float] = None
    preferred_role: Optional[str] = None
    preferred_location: Optional[str] = None
    bio: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    resume_url: Optional[str] = None

    @field_validator("linkedin_url", "github_url")
    @classmethod
    def validate_social_urls(cls, value, info):
        if value is None or value == "":
            return value
        value = value.strip()
        parsed = urlparse(value)
        host = (parsed.hostname or "").lower().removeprefix("www.")
        domain = "linkedin.com" if info.field_name == "linkedin_url" else "github.com"
        if (parsed.scheme not in {"http", "https"} or not host or "." not in host
                or any(ch.isspace() for ch in value)
                or not (host == domain or host.endswith("." + domain))):
            raise ValueError(f"Enter a valid {info.field_name.replace('_url', '').title()} profile URL.")
        return value


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    college_name: Optional[str]
    department: Optional[str]
    year_of_study: Optional[int]
    graduation_year: Optional[int]
    cgpa: Optional[float]
    preferred_role: Optional[str]
    preferred_location: Optional[str]
    bio: Optional[str]
    linkedin_url: Optional[str]
    github_url: Optional[str]
    portfolio_url: Optional[str]
    resume_url: Optional[str]
    profile_completion_percentage: int
    profile_visibility: str
    full_name: Optional[str] = None
    email: Optional[str] = None

    class Config:
        from_attributes = True


class PrivacySettingsUpdate(BaseModel):
    profile_visibility: str
    allow_company_contact: bool
    allow_resume_view: bool
    allow_academic_details_view: bool

    @field_validator("profile_visibility")
    @classmethod
    def validate_visibility(cls, v):
        allowed = ["public_to_verified_companies", "visible_after_application_only", "private"]
        if v not in allowed:
            raise ValueError(f"profile_visibility must be one of {allowed}")
        return v


class PrivacySettingsResponse(BaseModel):
    profile_visibility: str
    allow_company_contact: bool
    allow_resume_view: bool
    allow_academic_details_view: bool
    consent_updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class StudentSkillCreate(BaseModel):
    skill_id: int
    proficiency_level: int

    @field_validator("proficiency_level")
    @classmethod
    def validate_level(cls, v):
        if v < 0 or v > 5:
            raise ValueError("proficiency_level must be between 0 and 5")
        return v


class StudentSkillUpdate(BaseModel):
    proficiency_level: int

    @field_validator("proficiency_level")
    @classmethod
    def validate_level(cls, v):
        if v < 0 or v > 5:
            raise ValueError("proficiency_level must be between 0 and 5")
        return v


class StudentSkillResponse(BaseModel):
    id: int
    skill_id: int
    skill_name: Optional[str] = None
    category: Optional[str] = None
    proficiency_level: int
    source: str
    assessment_score: Optional[int]
    is_verified: bool

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None
    technologies: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None


class ProjectResponse(ProjectCreate):
    id: int

    class Config:
        from_attributes = True


class CertificateCreate(BaseModel):
    title: str
    issuer: Optional[str] = None
    credential_url: Optional[str] = None
    issue_date: Optional[datetime] = None


class CertificateResponse(CertificateCreate):
    id: int

    class Config:
        from_attributes = True


class RecommendationResponse(BaseModel):
    id: int
    skill_id: Optional[int]
    title: str
    description: Optional[str]
    resource_type: str
    resource_url: Optional[str]
    priority: str
    is_completed: bool

    class Config:
        from_attributes = True
