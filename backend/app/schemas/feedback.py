from typing import Optional
from datetime import datetime
from pydantic import BaseModel, field_validator


def _validate_rating(v):
    if v < 1 or v > 5:
        raise ValueError("Ratings must be between 1 and 5")
    return v


class FeedbackCreate(BaseModel):
    feedback_stage: str = "interview"  # interview, internship_completion, final_selection
    technical_skills_rating: int
    communication_rating: int
    problem_solving_rating: int
    teamwork_rating: int
    professionalism_rating: int
    strengths: Optional[str] = None
    improvement_areas: Optional[str] = None
    recommended_skills: Optional[str] = None
    comments: Optional[str] = None
    is_visible_to_student: bool = True

    @field_validator(
        "technical_skills_rating", "communication_rating", "problem_solving_rating",
        "teamwork_rating", "professionalism_rating"
    )
    @classmethod
    def val_ratings(cls, v):
        return _validate_rating(v)


class FeedbackUpdate(BaseModel):
    feedback_stage: Optional[str] = None
    technical_skills_rating: Optional[int] = None
    communication_rating: Optional[int] = None
    problem_solving_rating: Optional[int] = None
    teamwork_rating: Optional[int] = None
    professionalism_rating: Optional[int] = None
    strengths: Optional[str] = None
    improvement_areas: Optional[str] = None
    recommended_skills: Optional[str] = None
    comments: Optional[str] = None
    is_visible_to_student: Optional[bool] = None


class FeedbackResponse(BaseModel):
    id: int
    application_id: int
    company_id: int
    student_id: int
    opportunity_id: int
    company_name: Optional[str] = None
    opportunity_title: Optional[str] = None
    feedback_stage: str
    technical_skills_rating: int
    communication_rating: int
    problem_solving_rating: int
    teamwork_rating: int
    professionalism_rating: int
    strengths: Optional[str]
    improvement_areas: Optional[str]
    recommended_skills: Optional[str]
    comments: Optional[str]
    is_visible_to_student: bool
    created_at: datetime

    class Config:
        from_attributes = True
