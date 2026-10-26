from typing import Optional
from pydantic import BaseModel


class SkillCreate(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None


class SkillUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class SkillResponse(BaseModel):
    id: int
    name: str
    category: Optional[str]
    description: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True
