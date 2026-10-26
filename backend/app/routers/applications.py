from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity
from app.models.application import Application
from app.schemas.application import ApplicationCreate, ApplicationResponse
from app.services import matching, recommendations

router = APIRouter(tags=["Applications"])


def _to_response(app_: Application) -> ApplicationResponse:
    resp = ApplicationResponse.model_validate(app_)
    resp.opportunity_title = app_.opportunity.title if app_.opportunity else None
    resp.company_name = app_.opportunity.company.company_name if app_.opportunity and app_.opportunity.company else None
    resp.student_name = app_.student.user.full_name if app_.student and app_.student.user else None
    return resp


@router.post("/api/v1/opportunities/{opportunity_id}/apply", response_model=ApplicationResponse, status_code=201)
def apply_to_opportunity(opportunity_id: int, payload: ApplicationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Student profile not found.")

    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    if opp.status != "active":
        raise HTTPException(status_code=400, detail="This opportunity is not currently accepting applications.")

    from datetime import datetime, timezone
    if opp.deadline and opp.deadline.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="The application deadline has passed.")

    existing = db.query(Application).filter(
        Application.student_id == profile.id, Application.opportunity_id == opportunity_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="You have already applied to this opportunity.")

    match_result = matching.compute_match(db, profile, opp)
    application = Application(
        student_id=profile.id,
        opportunity_id=opportunity_id,
        match_score=match_result["match_score"],
        cover_letter=payload.cover_letter,
    )
    db.add(application)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="You have already applied to this opportunity.")
    db.refresh(application)
    recommendations.generate_from_match(db, profile.id, match_result)
    return _to_response(application)


@router.get("/api/v1/applications/me", response_model=List[ApplicationResponse])
def my_applications(db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        return []
    apps = db.query(Application).filter(Application.student_id == profile.id).order_by(Application.applied_at.desc()).all()
    return [_to_response(a) for a in apps]


@router.put("/api/v1/applications/{application_id}/withdraw", response_model=ApplicationResponse)
def withdraw_application(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    app_ = db.query(Application).filter(Application.id == application_id).first()
    if not app_:
        raise HTTPException(status_code=404, detail="Application not found.")
    if not profile or app_.student_id != profile.id:
        raise HTTPException(status_code=403, detail="You can only withdraw your own applications.")
    if app_.status != "applied":
        raise HTTPException(status_code=400, detail="Only applications still in 'applied' status can be withdrawn.")
    app_.status = "withdrawn"
    db.commit()
    db.refresh(app_)
    return _to_response(app_)
