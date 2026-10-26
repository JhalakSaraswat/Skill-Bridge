from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, field_validator


class OpportunitySkillCreate(BaseModel):
    skill_id: int
    required_level: int
    importance_weight: int
    is_mandatory: bool = False

    @field_validator("required_level")
    @classmethod
    def val_required(cls, v):
        if v < 1 or v > 5:
            raise ValueError("required_level must be 1-5")
        return v

    @field_validator("importance_weight")
    @classmethod
    def val_weight(cls, v):
        if v < 1 or v > 5:
            raise ValueError("importance_weight must be 1-5")
        return v


class OpportunitySkillResponse(BaseModel):
    id: int
    skill_id: int
    skill_name: Optional[str] = None
    required_level: int
    importance_weight: int
    is_mandatory: bool

    class Config:
        from_attributes = True


class OpportunityCreate(BaseModel):
    title: str
    description: Optional[str] = None
    opportunity_type: str = "internship"
    location: Optional[str] = None
    work_mode: str = "onsite"
    stipend_or_salary: Optional[str] = None
    duration: Optional[str] = None
    openings: int = 1
    minimum_cgpa: Optional[float] = None
    allowed_departments: Optional[str] = None
    deadline: Optional[datetime] = None
    status: str = "active"
    required_skills: List[OpportunitySkillCreate] = []


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    opportunity_type: Optional[str] = None
    location: Optional[str] = None
    work_mode: Optional[str] = None
    stipend_or_salary: Optional[str] = None
    duration: Optional[str] = None
    openings: Optional[int] = None
    minimum_cgpa: Optional[float] = None
    allowed_departments: Optional[str] = None
    deadline: Optional[datetime] = None
    status: Optional[str] = None
    required_skills: Optional[List[OpportunitySkillCreate]] = None


class OpportunityResponse(BaseModel):
    id: int
    company_id: int
    company_name: Optional[str] = None
    title: str
    description: Optional[str]
    opportunity_type: str
    location: Optional[str]
    work_mode: str
    stipend_or_salary: Optional[str]
    duration: Optional[str]
    openings: int
    minimum_cgpa: Optional[float]
    allowed_departments: Optional[str]
    deadline: Optional[datetime]
    status: str
    required_skills: List[OpportunitySkillResponse] = []
    match_score: Optional[float] = None
    applicant_count: Optional[int] = None

    class Config:
        from_attributes = True


class SkillMatchDetail(BaseModel):
    skill_id: int
    skill_name: str
    student_level: int
    required_level: int
    importance_weight: int
    is_mandatory: bool
    status: str  # matched, partial, missing


class MatchResult(BaseModel):
    opportunity_id: int
    match_score: float
    match_category: str  # strong, moderate, low
    eligibility_status: str  # eligible, not_eligible
    eligibility_reasons: List[str]
    matched_skills: List[SkillMatchDetail]
    partially_matched_skills: List[SkillMatchDetail]
    missing_skills: List[SkillMatchDetail]
    mandatory_missing_skills: List[SkillMatchDetail]
    skill_gap_summary: str
