from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from fastapi.security import OAuth2PasswordBearer
from app.core.dependencies import require_company, require_student, get_current_user
from app.core.security import decode_access_token
from app.models.user import User
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.profile import CompanyProfile, StudentProfile
from app.models.application import Application
from app.schemas.opportunity import OpportunityCreate, OpportunityUpdate, OpportunityResponse, MatchResult
from app.services import matching, recommendations

router = APIRouter(prefix="/api/v1/opportunities", tags=["Opportunities"])

_optional_oauth2 = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login", auto_error=False)


def get_optional_student_profile(db: Session, token: Optional[str]) -> Optional[StudentProfile]:
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    return db.query(StudentProfile).filter(StudentProfile.user_id == int(user_id)).first()


def _to_response(opp: Opportunity, db: Session, student_profile: Optional[StudentProfile] = None) -> OpportunityResponse:
    resp = OpportunityResponse.model_validate(opp)
    resp.company_name = opp.company.company_name if opp.company else None
    resp.applicant_count = db.query(Application).filter(Application.opportunity_id == opp.id).count()
    for rs, orm_rs in zip(resp.required_skills, opp.required_skills):
        rs.skill_name = orm_rs.skill.name if orm_rs.skill else None
    if student_profile:
        result = matching.compute_match(db, student_profile, opp)
        resp.match_score = result["match_score"]
    return resp


@router.get("", response_model=List[OpportunityResponse])
def list_opportunities(
    search: Optional[str] = None,
    opportunity_type: Optional[str] = None,
    location: Optional[str] = None,
    work_mode: Optional[str] = None,
    skill: Optional[str] = None,
    minimum_match_score: Optional[float] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(_optional_oauth2),
):
    q = db.query(Opportunity).filter(Opportunity.status == "active")
    if search:
        q = q.filter(Opportunity.title.ilike(f"%{search}%"))
    if opportunity_type:
        q = q.filter(Opportunity.opportunity_type == opportunity_type)
    if location:
        q = q.filter(Opportunity.location.ilike(f"%{location}%"))
    if work_mode:
        q = q.filter(Opportunity.work_mode == work_mode)
    if skill:
        q = q.join(OpportunitySkill).join(OpportunitySkill.skill).filter(
            OpportunitySkill.skill.has(name=skill)
        )

    opportunities = q.order_by(Opportunity.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    student_profile = get_optional_student_profile(db, token)
    results = [_to_response(o, db, student_profile) for o in opportunities]
    if minimum_match_score is not None and student_profile:
        results = [r for r in results if (r.match_score or 0) >= minimum_match_score]
    return results


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(opportunity_id: int, db: Session = Depends(get_db), token: Optional[str] = Depends(_optional_oauth2)):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    student_profile = get_optional_student_profile(db, token)
    return _to_response(opp, db, student_profile)


@router.post("", response_model=OpportunityResponse, status_code=201)
def create_opportunity(payload: OpportunityCreate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company:
        raise HTTPException(status_code=400, detail="Company profile not found.")

    data = payload.model_dump(exclude={"required_skills"})
    opp = Opportunity(company_id=company.id, **data)
    db.add(opp)
    db.commit()
    db.refresh(opp)

    for rs in payload.required_skills:
        db.add(OpportunitySkill(opportunity_id=opp.id, **rs.model_dump()))
    db.commit()
    db.refresh(opp)
    return _to_response(opp, db)


@router.put("/{opportunity_id}", response_model=OpportunityResponse)
def update_opportunity(opportunity_id: int, payload: OpportunityUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    if not company or opp.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only edit your own opportunities.")

    data = payload.model_dump(exclude_unset=True, exclude={"required_skills"})
    for k, v in data.items():
        setattr(opp, k, v)

    if payload.required_skills is not None:
        db.query(OpportunitySkill).filter(OpportunitySkill.opportunity_id == opp.id).delete()
        for rs in payload.required_skills:
            db.add(OpportunitySkill(opportunity_id=opp.id, **rs.model_dump()))

    db.commit()
    db.refresh(opp)
    return _to_response(opp, db)


@router.delete("/{opportunity_id}", status_code=204)
def delete_opportunity(opportunity_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_company)):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    if not company or opp.company_id != company.id:
        raise HTTPException(status_code=403, detail="You can only delete your own opportunities.")
    db.delete(opp)
    db.commit()
    return None


@router.get("/{opportunity_id}/match", response_model=MatchResult)
def get_match(opportunity_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found.")
    if not profile:
        raise HTTPException(status_code=400, detail="Student profile not found.")

    result = matching.compute_match(db, profile, opp)
    recommendations.generate_from_match(db, profile.id, result)
    return MatchResult(**result)
