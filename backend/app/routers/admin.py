from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.models.profile import CompanyProfile, StudentProfile
from app.models.opportunity import Opportunity
from app.models.application import Application
from app.models.feedback import IndustryFeedback
from app.schemas.company import CompanyProfileResponse
from app.schemas.dashboard import AdminDashboardResponse, ChartDataPoint
from app.schemas.feedback import FeedbackResponse
from app.services import analytics

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


@router.get("/dashboard", response_model=AdminDashboardResponse)
def admin_dashboard(db: Session = Depends(get_db), _=Depends(require_admin)):
    total_students = db.query(StudentProfile).count()
    total_companies = db.query(CompanyProfile).count()
    verified_companies = db.query(CompanyProfile).filter(CompanyProfile.is_verified == True).count()  # noqa: E712
    total_opportunities = db.query(Opportunity).count()
    total_applications = db.query(Application).count()

    return AdminDashboardResponse(
        total_students=total_students,
        total_companies=total_companies,
        verified_companies=verified_companies,
        total_opportunities=total_opportunities,
        total_applications=total_applications,
        most_demanded_skills=[ChartDataPoint(**d) for d in analytics.most_demanded_skills(db)],
        opportunity_type_breakdown=[ChartDataPoint(**d) for d in analytics.opportunity_type_breakdown(db)],
        application_status_breakdown=[ChartDataPoint(**d) for d in analytics.application_status_breakdown(db)],
    )


@router.get("/companies", response_model=List[CompanyProfileResponse])
def list_companies(search: Optional[str] = None, db: Session = Depends(get_db), _=Depends(require_admin)):
    q = db.query(CompanyProfile)
    if search:
        q = q.filter(CompanyProfile.company_name.ilike(f"%{search}%"))
    return q.all()


@router.put("/companies/{company_id}/verify", response_model=CompanyProfileResponse)
def verify_company(company_id: int, verified: bool = True, db: Session = Depends(get_db), _=Depends(require_admin)):
    company = db.query(CompanyProfile).filter(CompanyProfile.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found.")
    company.is_verified = verified
    db.commit()
    db.refresh(company)
    return company


@router.get("/students")
def list_students(search: Optional[str] = None, db: Session = Depends(get_db), _=Depends(require_admin)):
    q = db.query(StudentProfile)
    students = q.all()
    results = []
    for s in students:
        if search and s.user and search.lower() not in s.user.full_name.lower():
            continue
        results.append({
            "id": s.id, "full_name": s.user.full_name if s.user else None,
            "email": s.user.email if s.user else None,
            "college_name": s.college_name, "department": s.department,
            "cgpa": s.cgpa, "profile_visibility": s.profile_visibility,
        })
    return results


@router.get("/reports/skill-demand")
def skill_demand_report(db: Session = Depends(get_db), _=Depends(require_admin)):
    return {"skill_demand": analytics.most_demanded_skills(db, limit=20)}


@router.get("/reports/placement")
def placement_report(db: Session = Depends(get_db), _=Depends(require_admin)):
    return {"application_funnel": analytics.application_status_breakdown(db)}


@router.get("/feedback", response_model=List[FeedbackResponse])
def all_feedback(db: Session = Depends(get_db), _=Depends(require_admin)):
    rows = db.query(IndustryFeedback).all()
    results = []
    for f in rows:
        item = FeedbackResponse.model_validate(f)
        item.company_name = f.company.company_name if f.company else None
        item.opportunity_title = f.opportunity.title if f.opportunity else None
        results.append(item)
    return results


@router.get("/reports/feedback-analytics")
def feedback_analytics(db: Session = Depends(get_db), _=Depends(require_admin)):
    top_skills, top_improve = analytics.common_recommended_skills_and_improvements(db)
    return {
        "average_ratings": analytics.average_feedback_ratings(db),
        "common_recommended_skills": top_skills,
        "common_improvement_areas": top_improve,
    }
