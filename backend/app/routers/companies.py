from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_company

from app.models.user import User
from app.models.profile import CompanyProfile
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.application import Application

from app.schemas.company import (
    CompanyProfileUpdate,
    CompanyProfileResponse,
)

from app.schemas.application import (
    ApplicationResponse,
    ApplicationStatusUpdate,
)

from app.schemas.dashboard import (
    CompanyDashboardResponse,
    ChartDataPoint,
)

from app.services.privacy import (
    build_candidate_view,
)

from app.ml.predict import (
    generate_ml_recommendation,
)


router = APIRouter(
    prefix="/api/v1/company",
    tags=["Company"],
)


VALID_STATUSES = [
    "applied",
    "shortlisted",
    "assessment",
    "interview",
    "selected",
    "rejected",
    "withdrawn",
    "internship_completed",
]


# ============================================================
# COMPANY HELPERS
# ============================================================


def _get_company(
    db: Session,
    user: User,
) -> CompanyProfile:

    company = (
        db.query(CompanyProfile)
        .filter(
            CompanyProfile.user_id == user.id
        )
        .first()
    )

    if not company:
        raise HTTPException(
            status_code=400,
            detail="Company profile not found.",
        )

    return company


def _build_application_response(
    application: Application,
    company: CompanyProfile,
    opportunity: Optional[Opportunity] = None,
):
    """
    Convert an Application ORM object into the existing
    ApplicationResponse format.
    """

    opportunity = (
        opportunity
        or application.opportunity
    )

    response = ApplicationResponse.model_validate(
        application
    )

    response.opportunity_title = (
        opportunity.title
        if opportunity
        else None
    )

    response.company_name = (
        company.company_name
    )

    response.student_name = (
        application.student.user.full_name
        if (
            application.student
            and application.student.user
        )
        else None
    )

    return response


# ============================================================
# AI HELPERS
# ============================================================


def _safe_float(
    value,
    default: float = 0.0,
) -> float:

    try:
        if value is None:
            return default

        number = float(value)

        if number != number:
            return default

        return number

    except (
        TypeError,
        ValueError,
    ):
        return default


def _clamp(
    value: float,
    minimum: float = 0.0,
    maximum: float = 100.0,
) -> float:

    return max(
        minimum,
        min(
            maximum,
            value,
        ),
    )


def _calculate_ai_fit_score(
    ml_result: dict,
) -> float:
    """
    Build one company-facing AI fit score from the
    available ML signals.

    Components:

    Linear Regression
        estimated readiness / match score

    Classification models
        Logistic Regression
        KNN
        Decision Tree
        Random Forest

    Deterministic skill intelligence
        weighted skill match

    The score is an aggregated intelligence signal.
    It is NOT a guarantee of hiring.
    """

    skill_analysis = (
        ml_result.get(
            "skill_analysis",
            {},
        )
    )

    match_score = (
        ml_result.get(
            "match_score",
            {},
        )
    )

    classification = (
        ml_result.get(
            "classification",
            {},
        )
    )

    # --------------------------------------------------------
    # Linear Regression signal
    # --------------------------------------------------------

    linear_score = _safe_float(
        match_score.get("score"),
        None,
    )

    # --------------------------------------------------------
    # Classification probability signal
    # --------------------------------------------------------

    probabilities = []

    for model_name in [
        "logistic_regression",
        "knn",
        "decision_tree",
        "random_forest",
    ]:

        result = classification.get(
            model_name,
            {},
        )

        probability = result.get(
            "probability"
        )

        if probability is not None:

            probabilities.append(
                _safe_float(
                    probability
                ) * 100
            )

    classifier_score = (
        sum(probabilities)
        / len(probabilities)
        if probabilities
        else None
    )

    # --------------------------------------------------------
    # Skill signal
    # --------------------------------------------------------

    skill_score = _safe_float(
        skill_analysis.get(
            "weighted_skill_match"
        ),
        None,
    )

    # --------------------------------------------------------
    # Combine available signals
    # --------------------------------------------------------

    components = []

    if linear_score is not None:
        components.append(
            (
                linear_score,
                0.40,
            )
        )

    if classifier_score is not None:
        components.append(
            (
                classifier_score,
                0.35,
            )
        )

    if skill_score is not None:
        components.append(
            (
                skill_score,
                0.25,
            )
        )

    if not components:
        return 0.0

    total_weight = sum(
        weight
        for _, weight
        in components
    )

    weighted_score = sum(
        score * weight
        for score, weight
        in components
    ) / total_weight

    return round(
        _clamp(
            weighted_score
        ),
        2,
    )


def _classify_candidate(
    ai_fit_score: float,
    skill_analysis: dict,
) -> str:
    """
    Convert the AI fit signal into a company-friendly
    candidate category.

    Strong Fit
        high overall fit + strong mandatory coverage

    Trainable
        moderate fit or some skill gaps

    Weak Fit
        low fit / substantial gaps
    """

    mandatory_coverage = _safe_float(
        skill_analysis.get(
            "mandatory_coverage"
        )
    )

    weighted_match = _safe_float(
        skill_analysis.get(
            "weighted_skill_match"
        )
    )

    if (
        ai_fit_score >= 80
        and mandatory_coverage >= 80
    ):
        return "Strong Fit"

    if (
        ai_fit_score >= 60
        and (
            mandatory_coverage >= 50
            or weighted_match >= 60
        )
    ):
        return "Trainable"

    return "Weak Fit"


def _build_candidate_ai_summary(
    ml_result: dict,
) -> dict:
    """
    Convert raw six-model output into a concise
    company-facing intelligence summary.
    """

    skill_analysis = (
        ml_result.get(
            "skill_analysis",
            {},
        )
    )

    classification = (
        ml_result.get(
            "classification",
            {},
        )
    )

    ai_fit_score = (
        _calculate_ai_fit_score(
            ml_result
        )
    )

    status = _classify_candidate(
        ai_fit_score,
        skill_analysis,
    )

    matched_skills = [
        item.get("skill")
        for item
        in skill_analysis.get(
            "matched_skills",
            [],
        )
        if item.get("skill")
    ]

    missing_skills = [
        item.get("skill")
        for item
        in skill_analysis.get(
            "missing_skills",
            [],
        )
        if item.get("skill")
    ]

    mandatory_missing = [
        item.get("skill")
        for item
        in skill_analysis.get(
            "mandatory_missing_skills",
            [],
        )
        if item.get("skill")
    ]

    # --------------------------------------------------------
    # Model status
    # --------------------------------------------------------

    models = {}

    for model_name, model_result in classification.items():

        models[model_name] = {
            "status":
                model_result.get(
                    "status"
                ),

            "prediction":
                model_result.get(
                    "prediction"
                ),

            "probability":
                round(
                    _safe_float(
                        model_result.get(
                            "probability"
                        )
                    ) * 100,
                    2,
                )
                if model_result.get(
                    "probability"
                ) is not None
                else None,
        }

    # --------------------------------------------------------
    # Recommendation
    # --------------------------------------------------------

    if status == "Strong Fit":

        recommendation = (
            "Candidate is currently well aligned "
            "with the opportunity requirements."
        )

    elif status == "Trainable":

        if missing_skills:

            recommendation = (
                "Candidate has a usable foundation "
                "but should strengthen "
                + ", ".join(
                    missing_skills[:4]
                )
                + " before being considered fully job-ready."
            )

        else:

            recommendation = (
                "Candidate shows moderate fit "
                "and may become job-ready with "
                "targeted training."
            )

    else:

        recommendation = (
            "Candidate currently has substantial "
            "skill gaps relative to this opportunity."
        )

    # --------------------------------------------------------
    # Explainability
    # --------------------------------------------------------

    reasons = []

    if matched_skills:

        reasons.append(
            "Strong evidence: "
            + ", ".join(
                matched_skills[:6]
            )
        )

    if missing_skills:

        reasons.append(
            "Skill gaps: "
            + ", ".join(
                missing_skills[:6]
            )
        )

    if mandatory_missing:

        reasons.append(
            "Mandatory gaps: "
            + ", ".join(
                mandatory_missing[:6]
            )
        )

    return {

        "ai_fit_score":
            ai_fit_score,

        "status":
            status,

        "strengths":
            matched_skills[:8],

        "missing_skills":
            missing_skills[:8],

        "mandatory_missing_skills":
            mandatory_missing[:8],

        "mandatory_coverage":
            round(
                _safe_float(
                    skill_analysis.get(
                        "mandatory_coverage"
                    )
                ),
                2,
            ),

        "weighted_skill_match":
            round(
                _safe_float(
                    skill_analysis.get(
                        "weighted_skill_match"
                    )
                ),
                2,
            ),

        "recommendation":
            recommendation,

        "reasons":
            reasons,

        "models":
            models,

        "prediction_source":
            ml_result.get(
                "prediction_source"
            ),

        "is_synthetic_demo":
            ml_result.get(
                "is_synthetic_demo",
                False,
            ),

        "not_for_real_selection":
            True,
    }


# ============================================================
# PROFILE
# ============================================================


@router.get(
    "/me/profile",
    response_model=CompanyProfileResponse,
)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    return _get_company(
        db,
        current_user,
    )


@router.put(
    "/me/profile",
    response_model=CompanyProfileResponse,
)
def update_profile(
    payload: CompanyProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    updates = payload.model_dump(
        exclude_unset=True
    )

    linkedin = updates.get(
        "linkedin_url",
        company.linkedin_url,
    )

    github = updates.get(
        "github_url",
        company.github_url,
    )

    if not linkedin or not github:

        raise HTTPException(
            status_code=400,
            detail=(
                "LinkedIn and GitHub profile URLs "
                "are required. Please complete "
                "both fields."
            ),
        )

    for key, value in updates.items():
        setattr(
            company,
            key,
            value,
        )

    db.commit()
    db.refresh(company)

    return company


# ============================================================
# COMPANY DASHBOARD
# ============================================================


@router.get(
    "/me/dashboard",
    response_model=CompanyDashboardResponse,
)
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    opp_ids = [
        opportunity.id
        for opportunity
        in db.query(Opportunity)
        .filter(
            Opportunity.company_id
            == company.id
        )
        .all()
    ]

    active_count = (
        db.query(Opportunity)
        .filter(
            Opportunity.company_id
            == company.id,
            Opportunity.status
            == "active",
        )
        .count()
    )

    applications = (
        db.query(Application)
        .filter(
            Application.opportunity_id.in_(
                opp_ids
            )
        )
        .all()
        if opp_ids
        else []
    )

    shortlisted = sum(
        1
        for application
        in applications
        if application.status
        == "shortlisted"
    )

    selected = sum(
        1
        for application
        in applications
        if application.status
        == "selected"
    )

    skill_counts = {}

    for opportunity_id in opp_ids:

        rows = (
            db.query(OpportunitySkill)
            .filter(
                OpportunitySkill.opportunity_id
                == opportunity_id
            )
            .all()
        )

        for row in rows:

            name = (
                row.skill.name
                if row.skill
                else "Unknown"
            )

            skill_counts[name] = (
                skill_counts.get(
                    name,
                    0,
                )
                + 1
            )

    top_skills = sorted(
        skill_counts.items(),
        key=lambda item: -item[1],
    )[:5]

    return CompanyDashboardResponse(
        company_name=company.company_name,
        is_verified=company.is_verified,
        active_opportunities=active_count,
        total_applicants=len(
            applications
        ),
        shortlisted_candidates=shortlisted,
        selected_candidates=selected,
        top_required_skills=[
            ChartDataPoint(
                label=label,
                value=float(value),
            )
            for label, value
            in top_skills
        ],
    )


# ============================================================
# COMPANY OPPORTUNITIES
# ============================================================


@router.get(
    "/me/opportunities"
)
def my_opportunities(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    opportunities = (
        db.query(Opportunity)
        .filter(
            Opportunity.company_id
            == company.id
        )
        .order_by(
            Opportunity.created_at.desc()
        )
        .all()
    )

    results = []

    for opportunity in opportunities:

        applicant_count = (
            db.query(Application)
            .filter(
                Application.opportunity_id
                == opportunity.id
            )
            .count()
        )

        results.append({
            "id": opportunity.id,
            "title": opportunity.title,
            "opportunity_type":
                opportunity.opportunity_type,
            "status":
                opportunity.status,
            "location":
                opportunity.location,
            "deadline":
                opportunity.deadline,
            "applicant_count":
                applicant_count,
        })

    return results


# ============================================================
# COMPANY APPLICATIONS
# ============================================================


@router.get(
    "/applications",
    response_model=List[
        ApplicationResponse
    ],
)
def company_applications(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    opportunity_ids = [
        opportunity.id
        for opportunity
        in db.query(Opportunity)
        .filter(
            Opportunity.company_id
            == company.id
        )
        .all()
    ]

    if not opportunity_ids:
        return []

    query = (
        db.query(Application)
        .filter(
            Application.opportunity_id.in_(
                opportunity_ids
            )
        )
    )

    if status:
        query = query.filter(
            Application.status
            == status
        )

    applications = (
        query
        .order_by(
            Application.match_score.desc()
        )
        .all()
    )

    results = []

    for application in applications:

        response = _build_application_response(
            application,
            company,
        )

        results.append(
            response
        )

    return results


# ============================================================
# APPLICANTS
# ============================================================


@router.get(
    "/opportunities/{opportunity_id}/applicants",
    response_model=List[
        ApplicationResponse
    ],
)
def opportunity_applicants(
    opportunity_id: int,
    min_score: Optional[float] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    opportunity = (
        db.query(Opportunity)
        .filter(
            Opportunity.id
            == opportunity_id
        )
        .first()
    )

    if (
        not opportunity
        or opportunity.company_id
        != company.id
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "You can only view applicants "
                "for your own opportunities."
            ),
        )

    query = (
        db.query(Application)
        .filter(
            Application.opportunity_id
            == opportunity_id
        )
    )

    if status:

        query = query.filter(
            Application.status
            == status
        )

    applications = (
        query
        .order_by(
            Application.match_score.desc()
        )
        .all()
    )

    if min_score is not None:

        applications = [
            application
            for application
            in applications
            if (
                application.match_score
                >= min_score
            )
        ]

    results = []

    for application in applications:

        response = _build_application_response(
            application,
            company,
            opportunity,
        )

        results.append(
            response
        )

    return results


# ============================================================
# AI CANDIDATE INTELLIGENCE
# ============================================================


@router.get(
    "/opportunities/{opportunity_id}/ai-candidates"
)
def ai_candidate_intelligence(
    opportunity_id: int,
    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$",
    ),
    status: Optional[str] = None,
    min_ai_score: Optional[float] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):
    """
    AI Candidate Intelligence.

    Analyses applicants for one company-owned
    opportunity using the six ML models:

        Linear Regression
        Logistic Regression
        KNN
        Decision Tree
        Random Forest
        K-Means

    The endpoint also returns deterministic skill
    evidence so the company can understand WHY
    a candidate is considered strong or trainable.

    mode:
        auto = prefer real models, otherwise demo
        real = real models only
        demo = synthetic demo models only
    """

    company = _get_company(
        db,
        current_user,
    )

    opportunity = (
        db.query(Opportunity)
        .filter(
            Opportunity.id
            == opportunity_id
        )
        .first()
    )

    if not opportunity:

        raise HTTPException(
            status_code=404,
            detail="Opportunity not found.",
        )

    if (
        opportunity.company_id
        != company.id
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "You can only analyze candidates "
                "for your own opportunities."
            ),
        )

    query = (
        db.query(Application)
        .filter(
            Application.opportunity_id
            == opportunity_id
        )
    )

    if status:

        query = query.filter(
            Application.status
            == status
        )

    applications = query.all()

    candidates = []
    errors = []

    for application in applications:

        student = application.student

        if not student:

            continue

        try:

            ml_result = (
                generate_ml_recommendation(
                    student,
                    opportunity,
                    mode=mode,
                )
            )

            ai_summary = (
                _build_candidate_ai_summary(
                    ml_result
                )
            )

            # ------------------------------------------------
            # Privacy-aware company view
            # ------------------------------------------------

            candidate_view = (
                build_candidate_view(
                    student,
                    application,
                    company.id,
                )
            )

            # ------------------------------------------------
            # Do not expose hidden candidate details.
            # ML runs server-side using the student's
            # available profile data.
            # ------------------------------------------------

            result = {

                "application_id":
                    application.id,

                "candidate":
                    candidate_view,

                "application_status":
                    application.status,

                "existing_match_score":
                    round(
                        _safe_float(
                            application.match_score
                        ),
                        2,
                    ),

                "ai_fit_score":
                    ai_summary[
                        "ai_fit_score"
                    ],

                "status":
                    ai_summary[
                        "status"
                    ],

                "strengths":
                    ai_summary[
                        "strengths"
                    ],

                "missing_skills":
                    ai_summary[
                        "missing_skills"
                    ],

                "mandatory_missing_skills":
                    ai_summary[
                        "mandatory_missing_skills"
                    ],

                "mandatory_coverage":
                    ai_summary[
                        "mandatory_coverage"
                    ],

                "weighted_skill_match":
                    ai_summary[
                        "weighted_skill_match"
                    ],

                "recommendation":
                    ai_summary[
                        "recommendation"
                    ],

                "reasons":
                    ai_summary[
                        "reasons"
                    ],

                "models":
                    ai_summary[
                        "models"
                    ],

                "prediction_source":
                    ai_summary[
                        "prediction_source"
                    ],

                "is_synthetic_demo":
                    ai_summary[
                        "is_synthetic_demo"
                    ],

                "not_for_real_selection":
                    True,

                "warning":
                    ml_result.get(
                        "warning"
                    ),
            }

            if (
                min_ai_score is not None
                and result[
                    "ai_fit_score"
                ] < min_ai_score
            ):
                continue

            candidates.append(
                result
            )

        except Exception as error:

            print(
                "AI candidate analysis failed "
                f"for application "
                f"{application.id}: "
                f"{error}"
            )

            errors.append({
                "application_id":
                    application.id,

                "student_id":
                    student.id,

                "error":
                    str(error),
            })

    # --------------------------------------------------------
    # Ranking
    # --------------------------------------------------------

    candidates.sort(
        key=lambda candidate: (
            candidate[
                "ai_fit_score"
            ],
            candidate[
                "mandatory_coverage"
            ],
            candidate[
                "weighted_skill_match"
            ],
        ),
        reverse=True,
    )

    # --------------------------------------------------------
    # Add rank
    # --------------------------------------------------------

    for index, candidate in enumerate(
        candidates,
        start=1,
    ):

        candidate["rank"] = index

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    strong_fit_count = sum(
        1
        for candidate
        in candidates
        if candidate["status"]
        == "Strong Fit"
    )

    trainable_count = sum(
        1
        for candidate
        in candidates
        if candidate["status"]
        == "Trainable"
    )

    weak_fit_count = sum(
        1
        for candidate
        in candidates
        if candidate["status"]
        == "Weak Fit"
    )

    return {

        "opportunity": {

            "id":
                opportunity.id,

            "title":
                opportunity.title,

            "opportunity_type":
                opportunity.opportunity_type,

            "status":
                opportunity.status,

        },

        "company": {

            "id":
                company.id,

            "company_name":
                company.company_name,

        },

        "mode_requested":
            mode,

        "total_applicants":
            len(applications),

        "successful_predictions":
            len(candidates),

        "failed_predictions":
            len(errors),

        "summary": {

            "strong_fit":
                strong_fit_count,

            "trainable":
                trainable_count,

            "weak_fit":
                weak_fit_count,

        },

        "candidates":
            candidates,

        "errors":
            errors,

        "methodology": {

            "models": [
                "Linear Regression",
                "Logistic Regression",
                "KNN",
                "Decision Tree",
                "Random Forest",
                "K-Means",
            ],

            "purpose":
                "Candidate readiness, role suitability, similarity, explainability, robust classification and candidate segmentation.",

            "warning":
                (
                    "Synthetic demo models are for "
                    "product demonstration only and "
                    "must not be used as the sole basis "
                    "for hiring, rejection, or employment "
                    "decisions."
                ),

        },
    }


# ============================================================
# UPDATE APPLICATION STATUS
# ============================================================


@router.put(
    "/applications/{application_id}/status",
    response_model=ApplicationResponse,
)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    application = (
        db.query(Application)
        .filter(
            Application.id
            == application_id
        )
        .first()
    )

    if not application:

        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    if (
        application.opportunity.company_id
        != company.id
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "You can only update applications "
                "to your own opportunities."
            ),
        )

    if (
        payload.status
        not in VALID_STATUSES
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "status must be one of "
                f"{VALID_STATUSES}"
            ),
        )

    application.status = (
        payload.status
    )

    db.commit()
    db.refresh(application)

    return _build_application_response(
        application,
        company,
    )


# ============================================================
# COMPLETE INTERNSHIP
# ============================================================


@router.put(
    "/applications/{application_id}/complete-internship",
    response_model=ApplicationResponse,
)
def complete_internship(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    application = (
        db.query(Application)
        .filter(
            Application.id
            == application_id
        )
        .first()
    )

    if not application:

        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    if (
        application.opportunity.company_id
        != company.id
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "You can only manage applications "
                "to your own opportunities."
            ),
        )

    application.status = (
        "internship_completed"
    )

    db.commit()
    db.refresh(application)

    return _build_application_response(
        application,
        company,
    )


# ============================================================
# CANDIDATE DETAIL
# ============================================================


@router.get(
    "/applications/{application_id}/candidate"
)
def get_candidate_detail(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_company
    ),
):

    company = _get_company(
        db,
        current_user,
    )

    application = (
        db.query(Application)
        .filter(
            Application.id
            == application_id
        )
        .first()
    )

    if not application:

        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    if (
        application.opportunity.company_id
        != company.id
    ):

        raise HTTPException(
            status_code=403,
            detail=(
                "You can only view candidates "
                "for your own opportunities."
            ),
        )

    view = build_candidate_view(
        application.student,
        application,
        company.id,
    )

    view["application_id"] = (
        application.id
    )

    view["match_score"] = (
        application.match_score
    )

    view["application_status"] = (
        application.status
    )

    return view