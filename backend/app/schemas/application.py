from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class ApplicationCreate(BaseModel):
    cover_letter: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: int
    student_id: int
    opportunity_id: int
    opportunity_title: Optional[str] = None
    company_name: Optional[str] = None
    student_name: Optional[str] = None
    match_score: float
    status: str
    cover_letter: Optional[str]
    applied_at: datetime

    class Config:
        from_attributes = True


class ApplicationStatusUpdate(BaseModel):
    status: str
