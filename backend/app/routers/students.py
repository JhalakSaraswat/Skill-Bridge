from typing import List
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student, get_current_user
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.skill import Skill, StudentSkill
from app.models.project import Project
from app.models.certificate import Certificate
from app.models.recommendation import Recommendation
from app.models.opportunity import Opportunity
from app.models.feedback import IndustryFeedback

from app.schemas.student import (
    StudentProfileUpdate,
    StudentProfileResponse,
    PrivacySettingsUpdate,
    PrivacySettingsResponse,
    StudentSkillCreate,
    StudentSkillUpdate,
    StudentSkillResponse,
    ProjectCreate,
    ProjectResponse,
    CertificateCreate,
    CertificateResponse,
    RecommendationResponse,
)

from app.schemas.dashboard import (
    StudentDashboardResponse,
    ChartDataPoint,
)

from app.schemas.feedback import (
    FeedbackResponse,
)

from app.services import matching

from app.services.concept_gap_engine import (
    build_student_concept_gap_report,
)

from app.services.personalized_roadmap import (
    build_personalized_roadmap,
)


router = APIRouter(
    prefix="/api/v1/students",
    tags=["Students"],
)


# ============================================================
# PROFILE HELPERS
# ============================================================


def _get_or_create_profile(
    db: Session,
    user: User,
) -> StudentProfile:

    profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id
            == user.id
        )
        .first()
    )

    if not profile:

        profile = StudentProfile(
            user_id=user.id
        )

        db.add(profile)
        db.commit()
        db.refresh(profile)

    return profile


def _compute_completion(
    profile: StudentProfile,
    has_skills: bool,
) -> int:

    fields = [
        profile.college_name,
        profile.department,
        profile.year_of_study,
        profile.graduation_year,
        profile.cgpa,
        profile.preferred_role,
        profile.preferred_location,
        profile.bio,
        profile.linkedin_url,
        profile.github_url,
        profile.portfolio_url,
        profile.resume_url,
    ]

    filled = sum(
        1
        for field in fields
        if field
    )

    total = len(fields) + 1

    if has_skills:
        filled += 1

    return round(
        (filled / total) * 100
    )


# ============================================================
# PROFILE
# ============================================================


@router.get(
    "/me/profile",
    response_model=StudentProfileResponse,
)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    resp = (
        StudentProfileResponse
        .model_validate(profile)
    )

    resp.full_name = (
        current_user.full_name
    )

    resp.email = (
        current_user.email
    )

    return resp


@router.put(
    "/me/profile",
    response_model=StudentProfileResponse,
)
def update_my_profile(
    payload: StudentProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    updates = payload.model_dump(
        exclude_unset=True
    )

    linkedin = updates.get(
        "linkedin_url",
        profile.linkedin_url,
    )

    github = updates.get(
        "github_url",
        profile.github_url,
    )

    if not linkedin or not github:

        raise HTTPException(
            status_code=400,
            detail=(
                "LinkedIn and GitHub profile URLs "
                "are required. Please complete both fields."
            ),
        )

    for key, value in updates.items():
        setattr(
            profile,
            key,
            value,
        )

    has_skills = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id
        )
        .count()
        > 0
    )

    profile.profile_completion_percentage = (
        _compute_completion(
            profile,
            has_skills,
        )
    )

    db.commit()
    db.refresh(profile)

    resp = (
        StudentProfileResponse
        .model_validate(profile)
    )

    resp.full_name = (
        current_user.full_name
    )

    resp.email = (
        current_user.email
    )

    return resp


# ============================================================
# PRIVACY
# ============================================================


@router.get(
    "/me/privacy",
    response_model=PrivacySettingsResponse,
)
def get_privacy(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return profile


@router.put(
    "/me/privacy",
    response_model=PrivacySettingsResponse,
)
def update_privacy(
    payload: PrivacySettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    profile.profile_visibility = (
        payload.profile_visibility
    )

    profile.allow_company_contact = (
        payload.allow_company_contact
    )

    profile.allow_resume_view = (
        payload.allow_resume_view
    )

    profile.allow_academic_details_view = (
        payload.allow_academic_details_view
    )

    profile.consent_updated_at = (
        datetime.now(timezone.utc)
    )

    db.commit()
    db.refresh(profile)

    return profile


# ============================================================
# SKILLS
# ============================================================


@router.get(
    "/me/skills",
    response_model=List[StudentSkillResponse],
)
def get_my_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    rows = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id
        )
        .all()
    )

    results = []

    for row in rows:

        item = (
            StudentSkillResponse
            .model_validate(row)
        )

        item.skill_name = (
            row.skill.name
            if row.skill
            else None
        )

        item.category = (
            row.skill.category
            if row.skill
            else None
        )

        results.append(item)

    return results


@router.post(
    "/me/skills",
    response_model=StudentSkillResponse,
    status_code=201,
)
def add_my_skill(
    payload: StudentSkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    skill = (
        db.query(Skill)
        .filter(
            Skill.id
            == payload.skill_id
        )
        .first()
    )

    if not skill:

        raise HTTPException(
            status_code=404,
            detail="Skill not found.",
        )

    existing = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id,
            StudentSkill.skill_id
            == payload.skill_id,
        )
        .first()
    )

    if existing:

        raise HTTPException(
            status_code=400,
            detail=(
                "You have already added this skill. "
                "Use update instead."
            ),
        )

    ss = StudentSkill(
        student_id=profile.id,
        skill_id=payload.skill_id,
        proficiency_level=(
            payload.proficiency_level
        ),
        source="self_declared",
    )

    db.add(ss)

    profile.profile_completion_percentage = (
        _compute_completion(
            profile,
            True,
        )
    )

    db.commit()
    db.refresh(ss)

    item = (
        StudentSkillResponse
        .model_validate(ss)
    )

    item.skill_name = (
        skill.name
    )

    item.category = (
        skill.category
    )

    return item


@router.put(
    "/me/skills/{skill_id}",
    response_model=StudentSkillResponse,
)
def update_my_skill(
    skill_id: int,
    payload: StudentSkillUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    ss = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id,
            StudentSkill.skill_id
            == skill_id,
        )
        .first()
    )

    if not ss:

        raise HTTPException(
            status_code=404,
            detail="Student skill not found.",
        )

    ss.proficiency_level = (
        payload.proficiency_level
    )

    if ss.source == "self_declared":

        ss.source = "self_declared"

    db.commit()
    db.refresh(ss)

    item = (
        StudentSkillResponse
        .model_validate(ss)
    )

    item.skill_name = (
        ss.skill.name
        if ss.skill
        else None
    )

    item.category = (
        ss.skill.category
        if ss.skill
        else None
    )

    return item


@router.delete(
    "/me/skills/{skill_id}",
    status_code=204,
)
def delete_my_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    ss = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id,
            StudentSkill.skill_id
            == skill_id,
        )
        .first()
    )

    if not ss:

        raise HTTPException(
            status_code=404,
            detail="Student skill not found.",
        )

    db.delete(ss)
    db.commit()

    return None


# ============================================================
# PROJECTS
# ============================================================


@router.get(
    "/me/projects",
    response_model=List[ProjectResponse],
)
def get_my_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return (
        db.query(Project)
        .filter(
            Project.student_id
            == profile.id
        )
        .all()
    )


@router.post(
    "/me/projects",
    response_model=ProjectResponse,
    status_code=201,
)
def add_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    project = Project(
        student_id=profile.id,
        **payload.model_dump(),
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


@router.delete(
    "/me/projects/{project_id}",
    status_code=204,
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    project = (
        db.query(Project)
        .filter(
            Project.id
            == project_id,
            Project.student_id
            == profile.id,
        )
        .first()
    )

    if not project:

        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    db.delete(project)
    db.commit()

    return None


# ============================================================
# CERTIFICATES
# ============================================================


@router.get(
    "/me/certificates",
    response_model=List[CertificateResponse],
)
def get_my_certificates(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return (
        db.query(Certificate)
        .filter(
            Certificate.student_id
            == profile.id
        )
        .all()
    )


@router.post(
    "/me/certificates",
    response_model=CertificateResponse,
    status_code=201,
)
def add_certificate(
    payload: CertificateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    cert = Certificate(
        student_id=profile.id,
        **payload.model_dump(),
    )

    db.add(cert)
    db.commit()
    db.refresh(cert)

    return cert


@router.delete(
    "/me/certificates/{certificate_id}",
    status_code=204,
)
def delete_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    cert = (
        db.query(Certificate)
        .filter(
            Certificate.id
            == certificate_id,
            Certificate.student_id
            == profile.id,
        )
        .first()
    )

    if not cert:

        raise HTTPException(
            status_code=404,
            detail="Certificate not found.",
        )

    db.delete(cert)
    db.commit()

    return None


# ============================================================
# SKILL GAP
# ============================================================


@router.get(
    "/me/skill-gap"
)
def get_skill_gap(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    opportunities = (
        db.query(Opportunity)
        .filter(
            Opportunity.status
            == "active"
        )
        .all()
    )

    gap_counter = {}

    for opportunity in opportunities:

        result = matching.compute_match(
            db,
            profile,
            opportunity,
        )

        for detail in (
            result["missing_skills"]
            + result[
                "partially_matched_skills"
            ]
        ):

            name = detail[
                "skill_name"
            ]

            gap_counter[name] = (
                gap_counter.get(
                    name,
                    0,
                )
                + 1
            )

    top_gaps = sorted(
        gap_counter.items(),
        key=lambda x: -x[1],
    )[:10]

    return {
        "top_skill_gaps": [
            {
                "skill": key,
                "frequency": value,
            }
            for key, value in top_gaps
        ]
    }


# ============================================================
# CONCEPT GAP
# ============================================================


@router.get(
    "/me/concept-gap"
)
def get_concept_gap(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return build_student_concept_gap_report(
        db,
        profile.id,
    )


# ============================================================
# PERSONALIZED ROADMAP
# ============================================================


@router.get(
    "/me/personalized-roadmap"
)
def get_personalized_roadmap(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return build_personalized_roadmap(
        db,
        profile.id,
    )


# ============================================================
# RECOMMENDATIONS
# ============================================================


@router.get(
    "/me/recommendations",
    response_model=List[
        RecommendationResponse
    ],
)
def get_my_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    return (
        db.query(Recommendation)
        .filter(
            Recommendation.student_id
            == profile.id
        )
        .order_by(
            Recommendation.priority,
            Recommendation.created_at.desc(),
        )
        .all()
    )


@router.put(
    "/me/recommendations/{recommendation_id}/complete",
    response_model=RecommendationResponse,
)
def complete_recommendation(
    recommendation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    rec = (
        db.query(Recommendation)
        .filter(
            Recommendation.id
            == recommendation_id,
            Recommendation.student_id
            == profile.id,
        )
        .first()
    )

    if not rec:

        raise HTTPException(
            status_code=404,
            detail="Recommendation not found.",
        )

    rec.is_completed = True

    db.commit()
    db.refresh(rec)

    return rec


# ============================================================
# INDUSTRY FEEDBACK
# ============================================================


@router.get(
    "/me/feedback",
    response_model=List[
        FeedbackResponse
    ],
)
def get_my_feedback(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    rows = (
        db.query(IndustryFeedback)
        .filter(
            IndustryFeedback.student_id
            == profile.id,
            IndustryFeedback.is_visible_to_student
            == True,  # noqa: E712
        )
        .all()
    )

    results = []

    for row in rows:

        item = (
            FeedbackResponse
            .model_validate(row)
        )

        item.company_name = (
            row.company.company_name
            if row.company
            else None
        )

        item.opportunity_title = (
            row.opportunity.title
            if row.opportunity
            else None
        )

        results.append(item)

    return results


# ============================================================
# DASHBOARD
# ============================================================


@router.get(
    "/me/dashboard",
    response_model=StudentDashboardResponse,
)
def student_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_student
    ),
):

    profile = _get_or_create_profile(
        db,
        current_user,
    )

    skills = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id
            == profile.id
        )
        .all()
    )

    total_skills = len(skills)

    verified_skills = sum(
        1
        for skill in skills
        if skill.is_verified
    )

    from app.models.application import (
        Application,
    )

    apps = (
        db.query(Application)
        .filter(
            Application.student_id
            == profile.id
        )
        .all()
    )

    status_summary = {}

    for application in apps:

        status_summary[
            application.status
        ] = (
            status_summary.get(
                application.status,
                0,
            )
            + 1
        )

    gap_data = get_skill_gap(
        db=db,
        current_user=current_user,
    )

    top_gaps = [
        gap["skill"]
        for gap in gap_data[
            "top_skill_gaps"
        ][:5]
    ]

    skills_chart = [
        ChartDataPoint(
            label=(
                skill.skill.name
                if skill.skill
                else "Unknown"
            ),
            value=skill.proficiency_level,
        )
        for skill in skills
    ]

    rec_count = (
        db.query(Recommendation)
        .filter(
            Recommendation.student_id
            == profile.id,
            Recommendation.is_completed
            == False,  # noqa: E712
        )
        .count()
    )

    from app.models.assessment import (
        AssessmentAttempt,
    )

    attempts = (
        db.query(AssessmentAttempt)
        .filter(
            AssessmentAttempt.student_id
            == profile.id,
            AssessmentAttempt.status
            == "submitted",
        )
        .all()
    )

    avg_score = None

    if attempts:

        avg_score = round(
            sum(
                attempt.score_percentage
                or 0
                for attempt in attempts
            )
            / len(attempts),
            2,
        )

    feedback_count = (
        db.query(IndustryFeedback)
        .filter(
            IndustryFeedback.student_id
            == profile.id,
            IndustryFeedback.is_visible_to_student
            == True,  # noqa: E712
        )
        .count()
    )

    return StudentDashboardResponse(
        full_name=(
            current_user.full_name
        ),
        profile_completion_percentage=(
            profile.profile_completion_percentage
        ),
        total_skills=total_skills,
        verified_skills=verified_skills,
        profile_visibility=(
            profile.profile_visibility
        ),
        application_status_summary=(
            status_summary
        ),
        top_skill_gaps=top_gaps,
        skills_chart=skills_chart,
        recommendations_count=rec_count,
        assessments_taken=len(
            attempts
        ),
        average_assessment_score=(
            avg_score
        ),
        recent_visible_feedback_count=(
            feedback_count
        ),
    )