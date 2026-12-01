from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_company

from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity
from app.models.application import Application

from app.ml.predict import (
    generate_ml_recommendation,
)


router = APIRouter(
    prefix="/api/v1/company/ml",
    tags=["Company ML"],
)


# ============================================================
# HELPERS
# ============================================================

def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def _get_company_id(
    opportunity: Opportunity,
) -> int | None:
    """
    Resolve the company owner from the existing
    Opportunity -> Company relationship.
    """

    company = getattr(
        opportunity,
        "company",
        None,
    )

    if company is None:
        return None

    return getattr(
        company,
        "id",
        None,
    )


def _company_owns_opportunity(
    opportunity: Opportunity,
    current_user: User,
) -> bool:
    """
    Verify that the authenticated company owns
    this opportunity.

    Supports the existing relationship structure
    without changing database models.
    """

    company = getattr(
        opportunity,
        "company",
        None,
    )

    if company is None:
        return False

    company_user_id = getattr(
        company,
        "user_id",
        None,
    )

    if company_user_id is not None:
        return (
            company_user_id
            == current_user.id
        )

    # Fallback for projects where the company
    # relationship itself maps through the user's id.
    company_id = getattr(
        company,
        "id",
        None,
    )

    user_company_id = getattr(
        current_user,
        "company_id",
        None,
    )

    if (
        company_id is not None
        and user_company_id is not None
    ):
        return (
            company_id
            == user_company_id
        )

    return False


def _get_owned_opportunity(
    db: Session,
    opportunity_id: int,
    current_user: User,
) -> Opportunity:

    opportunity = (
        db.query(Opportunity)
        .filter(
            Opportunity.id
            == opportunity_id
        )
        .first()
    )

    if opportunity is None:
        raise HTTPException(
            status_code=404,
            detail="Opportunity not found.",
        )

    if not _company_owns_opportunity(
        opportunity,
        current_user,
    ):
        raise HTTPException(
            status_code=403,
            detail=(
                "You can only access ML intelligence "
                "for your own opportunities."
            ),
        )

    return opportunity


def _extract_match_score(
    prediction: dict[str, Any],
) -> float:

    match_score = prediction.get(
        "match_score",
        {},
    )

    if isinstance(
        match_score,
        dict,
    ):
        return _safe_float(
            match_score.get(
                "score",
                0,
            )
        )

    return _safe_float(
        match_score
    )


def _extract_positive_probability(
    prediction: dict[str, Any],
) -> float:

    classification = prediction.get(
        "classification",
        {},
    )

    if not isinstance(
        classification,
        dict,
    ):
        return 0.0

    probabilities = []

    for model_result in classification.values():

        if not isinstance(
            model_result,
            dict,
        ):
            continue

        probability = model_result.get(
            "positive_probability"
        )

        if probability is None:
            probability = model_result.get(
                "probability"
            )

        if probability is not None:
            probabilities.append(
                _safe_float(
                    probability
                )
            )

    if not probabilities:
        return 0.0

    return (
        sum(probabilities)
        / len(probabilities)
    )


def _extract_vote_summary(
    prediction: dict[str, Any],
) -> dict[str, int]:

    vote_summary = prediction.get(
        "vote_summary",
        {},
    )

    if not isinstance(
        vote_summary,
        dict,
    ):
        return {
            "positive": 0,
            "negative": 0,
            "total": 0,
        }

    return {
        "positive": int(
            vote_summary.get(
                "positive",
                0,
            )
            or 0
        ),
        "negative": int(
            vote_summary.get(
                "negative",
                0,
            )
            or 0
        ),
        "total": int(
            vote_summary.get(
                "total",
                0,
            )
            or 0
        ),
    }


def _build_company_candidate(
    student: StudentProfile,
    application: Application,
    prediction: dict[str, Any],
) -> dict[str, Any]:

    skill_analysis = prediction.get(
        "skill_analysis",
        {},
    )

    if not isinstance(
        skill_analysis,
        dict,
    ):
        skill_analysis = {}

    assessment_analysis = prediction.get(
        "assessment_analysis",
        {},
    )

    if not isinstance(
        assessment_analysis,
        dict,
    ):
        assessment_analysis = {}

    match_score = _extract_match_score(
        prediction
    )

    positive_probability = (
        _extract_positive_probability(
            prediction
        )
    )

    votes = _extract_vote_summary(
        prediction
    )

    skill_coverage = _safe_float(
        skill_analysis.get(
            "skill_coverage",
            0,
        )
    )

    weighted_skill_match = _safe_float(
        skill_analysis.get(
            "weighted_skill_match",
            0,
        )
    )

    mandatory_coverage = _safe_float(
        skill_analysis.get(
            "mandatory_coverage",
            0,
        )
    )

    # --------------------------------------------------------
    # COMPANY FIT SCORE
    # --------------------------------------------------------
    #
    # This is an explainable aggregation layer.
    #
    # It does NOT retrain or alter the six ML models.
    #
    # ML:
    #   45% model match score
    #   25% positive classification probability
    #
    # Skill evidence:
    #   20% weighted skill match
    #   10% mandatory coverage
    #
    # --------------------------------------------------------

    company_fit_score = (
        match_score * 0.45
        + positive_probability * 100 * 0.25
        + weighted_skill_match * 0.20
        + mandatory_coverage * 0.10
    )

    company_fit_score = max(
        0.0,
        min(
            100.0,
            company_fit_score,
        ),
    )

    if company_fit_score >= 80:
        readiness = "ready"

    elif company_fit_score >= 60:
        readiness = "strong_fit"

    elif company_fit_score >= 40:
        readiness = "trainable"

    else:
        readiness = "needs_development"

    missing_skills = (
        skill_analysis.get(
            "missing_skills",
            [],
        )
    )

    matched_skills = (
        skill_analysis.get(
            "matched_skills",
            [],
        )
    )

    if not isinstance(
        missing_skills,
        list,
    ):
        missing_skills = []

    if not isinstance(
        matched_skills,
        list,
    ):
        matched_skills = []

    return {
        "student_id": student.id,

        "application_id": application.id,

        "candidate_name": (
            getattr(
                student,
                "full_name",
                None,
            )
            or getattr(
                getattr(
                    student,
                    "user",
                    None,
                ),
                "full_name",
                None,
            )
            or "Student"
        ),

        "application_status": (
            getattr(
                application,
                "status",
                None,
            )
        ),

        "company_fit_score": round(
            company_fit_score,
            2,
        ),

        "readiness": readiness,

        "ml_match_score": round(
            match_score,
            2,
        ),

        "suitability_probability": round(
            positive_probability * 100,
            2,
        ),

        "model_votes": votes,

        "skill_coverage": round(
            skill_coverage,
            2,
        ),

        "weighted_skill_match": round(
            weighted_skill_match,
            2,
        ),

        "mandatory_coverage": round(
            mandatory_coverage,
            2,
        ),

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "assessment_analysis": (
            assessment_analysis
        ),

        "prediction_source": (
            prediction.get(
                "prediction_source"
            )
        ),

        "is_synthetic_demo": bool(
            prediction.get(
                "is_synthetic_demo",
                False,
            )
        ),

        "warning": prediction.get(
            "warning"
        ),

        "models_used": prediction.get(
            "models_used",
            [],
        ),
    }


# ============================================================
# 1. COMPANY ML STATUS
# ============================================================

@router.get("/status")
def company_ml_status(
    current_user: User = Depends(
        require_company
    ),
):
    """
    Company-side ML capability status.
    """

    return {
        "status": "ok",

        "role": "company",

        "capabilities": [
            "candidate_ranking",
            "candidate_fit_prediction",
            "skill_gap_analysis",
            "candidate_readiness",
            "model_vote_explanation",
            "candidate_segmentation",
        ],

        "models": [
            "Linear Regression",
            "Logistic Regression",
            "KNN",
            "Decision Tree",
            "Random Forest",
            "K-Means",
        ],

        "note": (
            "ML intelligence is decision support. "
            "It must not be used as an automatic "
            "employment decision."
        ),
    }


# ============================================================
# 2. OPPORTUNITY CANDIDATES
# ============================================================

@router.get(
    "/opportunities/{opportunity_id}/candidates"
)
def rank_candidates(
    opportunity_id: int,

    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),

    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$",
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_company
    ),
):
    """
    Rank applicants for one company opportunity.

    Pipeline:

        Applicants
             ↓
        Student profiles
             ↓
        Existing six-model engine
             ↓
        Skill analysis
             ↓
        Fit score
             ↓
        Ready / Strong Fit / Trainable
             ↓
        Ranked candidates
    """

    opportunity = _get_owned_opportunity(
        db,
        opportunity_id,
        current_user,
    )

    applications = (
        db.query(Application)
        .filter(
            Application.opportunity_id
            == opportunity_id
        )
        .all()
    )

    if not applications:

        return {
            "status": "ok",

            "opportunity_id": (
                opportunity.id
            ),

            "opportunity_title": (
                opportunity.title
            ),

            "candidate_count": 0,

            "candidates": [],

            "message": (
                "No candidates have applied "
                "to this opportunity yet."
            ),
        }

    candidates = []

    processed_student_ids = set()

    for application in applications:

        student = getattr(
            application,
            "student",
            None,
        )

        if student is None:
            continue

        if student.id in (
            processed_student_ids
        ):
            continue

        processed_student_ids.add(
            student.id
        )

        try:

            prediction = (
                generate_ml_recommendation(
                    student=student,
                    opportunity=opportunity,
                    mode=mode,
                )
            )

            candidate = (
                _build_company_candidate(
                    student,
                    application,
                    prediction,
                )
            )

            candidates.append(
                candidate
            )

        except Exception as error:

            candidates.append({
                "student_id": student.id,

                "application_id": (
                    application.id
                ),

                "candidate_name": (
                    getattr(
                        student,
                        "full_name",
                        None,
                    )
                    or "Student"
                ),

                "application_status": (
                    getattr(
                        application,
                        "status",
                        None,
                    )
                ),

                "company_fit_score": 0,

                "readiness": (
                    "prediction_unavailable"
                ),

                "prediction_source": None,

                "is_synthetic_demo": False,

                "error": str(error),
            })

    candidates.sort(
        key=lambda item: _safe_float(
            item.get(
                "company_fit_score",
                0,
            )
        ),
        reverse=True,
    )

    candidates = candidates[
        :limit
    ]

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    ready_count = sum(
        1
        for item in candidates
        if item.get(
            "readiness"
        )
        == "ready"
    )

    strong_fit_count = sum(
        1
        for item in candidates
        if item.get(
            "readiness"
        )
        == "strong_fit"
    )

    trainable_count = sum(
        1
        for item in candidates
        if item.get(
            "readiness"
        )
        == "trainable"
    )

    return {
        "status": "ok",

        "opportunity_id": (
            opportunity.id
        ),

        "opportunity_title": (
            opportunity.title
        ),

        "candidate_count": len(
            candidates
        ),

        "summary": {
            "ready": ready_count,
            "strong_fit": (
                strong_fit_count
            ),
            "trainable": (
                trainable_count
            ),
        },

        "prediction_source": (
            "real"
            if candidates
            and all(
                item.get(
                    "prediction_source"
                )
                == "real"
                for item in candidates
                if item.get(
                    "prediction_source"
                )
            )
            else "synthetic_demo"
        ),

        "candidates": candidates,
    }


# ============================================================
# 3. SINGLE CANDIDATE INTELLIGENCE
# ============================================================

@router.get(
    "/opportunities/{opportunity_id}/candidates/{student_id}"
)
def candidate_intelligence(
    opportunity_id: int,
    student_id: int,

    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$",
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_company
    ),
):
    """
    Detailed ML intelligence for one applicant.
    """

    opportunity = _get_owned_opportunity(
        db,
        opportunity_id,
        current_user,
    )

    application = (
        db.query(Application)
        .filter(
            Application.opportunity_id
            == opportunity_id,
            Application.student_id
            == student_id,
        )
        .first()
    )

    if application is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "This student has not applied "
                "to this opportunity."
            ),
        )

    student = getattr(
        application,
        "student",
        None,
    )

    if student is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "Student profile not found."
            ),
        )

    try:

        prediction = (
            generate_ml_recommendation(
                student=student,
                opportunity=opportunity,
                mode=mode,
            )
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                "Candidate ML prediction failed: "
                f"{str(error)}"
            ),
        ) from error

    candidate = (
        _build_company_candidate(
            student,
            application,
            prediction,
        )
    )

    return {
        "status": "ok",

        "opportunity": {
            "id": opportunity.id,
            "title": opportunity.title,
        },

        "candidate": candidate,

        "ml_prediction": prediction,
    }