from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_company
from app.models.user import User
from app.models.profile import CompanyProfile
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.application import Application
from app.schemas.company import CompanyProfileUpdate, CompanyProfileResponse
from app.schemas.application import ApplicationResponse, ApplicationStatusUpdate
from app.schemas.dashboard import CompanyDashboardResponse, ChartDataPoint
from app.services.privacy import build_candidate_view

router = APIRouter(prefix="/api/v1/company", tags=["Company"])

VALID_STATUSES = ["applied", "shortlisted", "assessment", "interview", "selected", "rejected", "withdrawn", "internship_completed"]


def _get_company(db: Session, user: User) -> CompanyProfile:
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == user.id).first()
    if not company:
        raise HTTPException(status_code=400, detail="Company profile not found.")
    return company


@router.get("/me/profile", response_model=CompanyProfileResponse)
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    return _get_company(db, current_user)


@router.put("/me/profile", response_model=CompanyProfileResponse)
def update_profile(payload: CompanyProfileUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(company, k, v)
    db.commit()
    db.refresh(company)
    return company


@router.get("/me/dashboard", response_model=CompanyDashboardResponse)
def dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    opp_ids = [o.id for o in db.query(Opportunity).filter(Opportunity.company_id == company.id).all()]
    active_count = db.query(Opportunity).filter(Opportunity.company_id == company.id, Opportunity.status == "active").count()

    applications = db.query(Application).filter(Application.opportunity_id.in_(opp_ids)).all() if opp_ids else []
    shortlisted = sum(1 for a in applications if a.status == "shortlisted")
    selected = sum(1 for a in applications if a.status == "selected")

    skill_counts = {}
    for oid in opp_ids:
        rows = db.query(OpportunitySkill).filter(OpportunitySkill.opportunity_id == oid).all()
        for r in rows:
            name = r.skill.name if r.skill else "Unknown"
            skill_counts[name] = skill_counts.get(name, 0) + 1
    top_skills = sorted(skill_counts.items(), key=lambda x: -x[1])[:5]

    return CompanyDashboardResponse(
        company_name=company.company_name,
        is_verified=company.is_verified,
        active_opportunities=active_count,
        total_applicants=len(applications),
        shortlisted_candidates=shortlisted,
        selected_candidates=selected,
        top_required_skills=[ChartDataPoint(label=k, value=float(v)) for k, v in top_skills],
    )


@router.get("/me/opportunities")
def my_opportunities(db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    opps = db.query(Opportunity).filter(Opportunity.company_id == company.id).order_by(Opportunity.created_at.desc()).all()
    results = []
    for o in opps:
        applicant_count = db.query(Application).filter(Application.opportunity_id == o.id).count()
        results.append({
            "id": o.id, "title": o.title, "opportunity_type": o.opportunity_type,
            "status": o.status, "location": o.location, "deadline": o.deadline,
            "applicant_count": applicant_count,
        })
    return results


@router.get("/applications", response_model=List[ApplicationResponse])
def company_applications(status: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    opp_ids = [o.id for o in db.query(Opportunity).filter(Opportunity.company_id == company.id).all()]
    if not opp_ids:
        return []
    q = db.query(Application).filter(Application.opportunity_id.in_(opp_ids))
    if status:
        q = q.filter(Application.status == status)
    apps = q.order_by(Application.match_score.desc()).all()
    results = []
    for a in apps:
        resp = ApplicationResponse.model_validate(a)
        resp.opportunity_title = a.opportunity.title if a.opportunity else None
        resp.company_name = company.company_name
        resp.student_name = a.student.user.full_name if a.student and a.student.user else None
        results.append(resp)
    return results


@router.get("/opportunities/{opportunity_id}/applicants", response_model=List[ApplicationResponse])
def opportunity_applicants(
    opportunity_id: int, min_score: Optional[float] = None, status: Optional[str] = None,
    db: Session = Depends(get_db), current_user: User = Depends(require_company)
):
    company = _get_company(db, current_user)
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp or opp.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only view applicants for your own opportunities.")

    q = db.query(Application).filter(Application.opportunity_id == opportunity_id)
    if status:
        q = q.filter(Application.status == status)
    apps = q.order_by(Application.match_score.desc()).all()
    if min_score is not None:
        apps = [a for a in apps if a.match_score >= min_score]

    results = []
    for a in apps:
        resp = ApplicationResponse.model_validate(a)
        resp.opportunity_title = opp.title
        resp.company_name = company.company_name
        resp.student_name = a.student.user.full_name if a.student and a.student.user else "Candidate"
        results.append(resp)
    return results


@router.put("/applications/{application_id}/status", response_model=ApplicationResponse)
def update_application_status(application_id: int, payload: ApplicationStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    app_ = db.query(Application).filter(Application.id == application_id).first()
    if not app_:
        raise HTTPException(status_code=404, detail="Application not found.")
    if app_.opportunity.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only update applications to your own opportunities.")
    if payload.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"status must be one of {VALID_STATUSES}")
    app_.status = payload.status
    db.commit()
    db.refresh(app_)
    resp = ApplicationResponse.model_validate(app_)
    resp.opportunity_title = app_.opportunity.title
    resp.company_name = company.company_name
    resp.student_name = app_.student.user.full_name if app_.student and app_.student.user else None
    return resp


@router.put("/applications/{application_id}/complete-internship", response_model=ApplicationResponse)
def complete_internship(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    app_ = db.query(Application).filter(Application.id == application_id).first()
    if not app_:
        raise HTTPException(status_code=404, detail="Application not found.")
    if app_.opportunity.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only manage applications to your own opportunities.")
    app_.status = "internship_completed"
    db.commit()
    db.refresh(app_)
    resp = ApplicationResponse.model_validate(app_)
    resp.opportunity_title = app_.opportunity.title
    resp.company_name = company.company_name
    return resp


@router.get("/applications/{application_id}/candidate")
def get_candidate_detail(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = _get_company(db, current_user)
    app_ = db.query(Application).filter(Application.id == application_id).first()
    if not app_:
        raise HTTPException(status_code=404, detail="Application not found.")
    if app_.opportunity.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only view candidates for your own opportunities.")

    view = build_candidate_view(app_.student, app_, company.id)
    view["application_id"] = app_.id
    view["match_score"] = app_.match_score
    view["application_status"] = app_.status
    return view
