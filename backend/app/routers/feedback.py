from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_company
from app.models.user import User
from app.models.profile import CompanyProfile
from app.models.application import Application
from app.models.feedback import IndustryFeedback
from app.schemas.feedback import FeedbackCreate, FeedbackUpdate, FeedbackResponse

router = APIRouter(tags=["Feedback"])

ALLOWED_STATUSES_FOR_FEEDBACK = ["interview", "selected", "internship_completed"]


def _to_response(f: IndustryFeedback) -> FeedbackResponse:
    resp = FeedbackResponse.model_validate(f)
    resp.company_name = f.company.company_name if f.company else None
    resp.opportunity_title = f.opportunity.title if f.opportunity else None
    return resp


@router.post("/api/v1/company/applications/{application_id}/feedback", response_model=FeedbackResponse, status_code=201)
def submit_feedback(application_id: int, payload: FeedbackCreate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    app_ = db.query(Application).filter(Application.id == application_id).first()
    if not app_:
        raise HTTPException(status_code=404, detail="Application not found.")
    if not company or app_.opportunity.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only submit feedback for your own candidates.")
    if app_.status not in ALLOWED_STATUSES_FOR_FEEDBACK:
        raise HTTPException(
            status_code=400,
            detail=f"Feedback can only be submitted when application status is one of {ALLOWED_STATUSES_FOR_FEEDBACK}."
        )
    existing = db.query(IndustryFeedback).filter(IndustryFeedback.application_id == application_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Feedback already exists for this application. Use update instead.")

    feedback = IndustryFeedback(
        application_id=application_id, company_id=company.id, student_id=app_.student_id,
        opportunity_id=app_.opportunity_id, **payload.model_dump(),
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return _to_response(feedback)


@router.get("/api/v1/company/applications/{application_id}/feedback", response_model=FeedbackResponse)
def get_feedback(application_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    feedback = db.query(IndustryFeedback).filter(IndustryFeedback.application_id == application_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found.")
    if not company or feedback.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only view your own feedback.")
    return _to_response(feedback)


@router.put("/api/v1/company/feedback/{feedback_id}", response_model=FeedbackResponse)
def update_feedback(feedback_id: int, payload: FeedbackUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    feedback = db.query(IndustryFeedback).filter(IndustryFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found.")
    if not company or feedback.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only edit your own feedback.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(feedback, k, v)
    db.commit()
    db.refresh(feedback)
    return _to_response(feedback)
