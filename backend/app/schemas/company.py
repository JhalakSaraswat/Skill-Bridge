from typing import Optional
from pydantic import BaseModel


class CompanyProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    company_description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    headquarters_location: Optional[str] = None
    logo_url: Optional[str] = None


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

    class Config:
        from_attributes = True
