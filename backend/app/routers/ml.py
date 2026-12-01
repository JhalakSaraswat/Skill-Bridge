"""
SkillBridge ML API Router

This router exposes the existing Python ML system through FastAPI.

Important:
- Training is NOT performed inside these request endpoints.
- Trained joblib models are loaded by predict.py.
- Real and synthetic-demo models remain separated.
- Synthetic predictions are clearly marked.
- Student endpoints use the authenticated student's own profile.
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student, require_admin
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity

from app.ml.predict import (
    generate_ml_recommendation,
    rank_opportunities_by_skill_fit,
    load_all_models,
)


router = APIRouter(
    prefix="/api/v1/ml",
    tags=["Machine Learning"],
)


# ============================================================
# HELPERS
# ============================================================

def _get_student_profile(
    db: Session,
    current_user: User,
) -> StudentProfile:
    """
    Get the authenticated student's profile.

    We never accept a student_id from the frontend for
    the normal student endpoints. This prevents one student
    from requesting another student's ML predictions.
    """

    profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id == current_user.id
        )
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    return profile


def _serialize_basic_opportunity(
    opportunity: Opportunity,
) -> Dict[str, Any]:
    """
    Convert an Opportunity SQLAlchemy object into
    a safe JSON-compatible summary.
    """

    company = getattr(
        opportunity,
        "company",
        None,
    )

    return {
        "id": opportunity.id,
        "title": opportunity.title,
        "description": opportunity.description,
        "opportunity_type": opportunity.opportunity_type,
        "location": opportunity.location,
        "work_mode": opportunity.work_mode,
        "minimum_cgpa": opportunity.minimum_cgpa,
        "deadline": (
            opportunity.deadline.isoformat()
            if opportunity.deadline
            else None
        ),
        "company": {
            "id": getattr(company, "id", None),
            "name": getattr(
                company,
                "company_name",
                None,
            ),
            "industry": getattr(
                company,
                "industry",
                None,
            ),
        },
    }


# ============================================================
# 1. ML SYSTEM STATUS
# ============================================================

@router.get("/status")
def get_ml_status(
    current_user: User = Depends(require_student),
):
    """
    Return the availability of all six trained models.

    This endpoint does NOT train anything.

    It is useful for:
    - frontend ML dashboard
    - debugging
    - demo
    - showing real vs synthetic model availability
    """

    models = load_all_models(mode="auto")

    result = {}

    for model_name, artifact in models.items():

        result[model_name] = {
            "model_name": artifact.get(
                "model_display_name",
                model_name,
            ),
            "available": artifact.get(
                "available",
                False,
            ),
            "prediction_source": artifact.get(
                "prediction_source"
            ),
            "is_synthetic_demo": artifact.get(
                "is_synthetic_demo",
                False,
            ),
            "metadata": artifact.get(
                "metadata",
                {},
            ),
            "error": artifact.get(
                "error"
            ),
        }

    return {
        "status": "ok",
        "models": result,
    }


# ============================================================
# ADMIN: REAL MODEL RETRAINING
# ============================================================

@router.post("/admin/retrain-real")
def retrain_real_ml_models(
    force: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """
    Safely check and retrain the real ML models.

    Training is restricted to administrators and is never
    performed by student prediction endpoints.

    The trainer only activates real models when the existing
    real-data eligibility thresholds are satisfied.
    """

    from app.ml.auto_retrain import maybe_retrain_real_models

    try:
        return maybe_retrain_real_models(
            db=db,
            force=force,
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Real ML retraining failed: "
                f"{str(error)}"
            ),
        )



# ============================================================
# 2. SINGLE OPPORTUNITY PREDICTION
# ============================================================

@router.get(
    "/student/me/opportunities/{opportunity_id}"
)
def predict_for_opportunity(
    opportunity_id: int,
    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """
    Generate a complete ML recommendation for:

        authenticated student
                  +
             opportunity

    Models used:

    Classification:
        Logistic Regression
        KNN
        Decision Tree
        Random Forest

    Regression:
        Linear Regression

    Clustering:
        K-Means

    Also returns deterministic skill-gap analysis.
    """

    student = _get_student_profile(
        db,
        current_user,
    )

    opportunity = (
        db.query(Opportunity)
        .filter(
            Opportunity.id == opportunity_id
        )
        .first()
    )

    if not opportunity:
        raise HTTPException(
            status_code=404,
            detail="Opportunity not found.",
        )

    try:

        recommendation = (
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
                "ML prediction failed: "
                f"{str(error)}"
            ),
        )

    return recommendation


# ============================================================
# 3. PERSONALIZED OPPORTUNITY RECOMMENDATIONS
# ============================================================

@router.get(
    "/student/me/recommendations"
)
def get_personalized_opportunities(
    limit: int = Query(
        default=10,
        ge=1,
        le=30,
    ),
    ml_predictions: int = Query(
        default=5,
        ge=1,
        le=10,
    ),
    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """
    Generate personalized opportunity recommendations.

    IMPORTANT PERFORMANCE DESIGN:

    We may have many opportunities.

    Running all six ML models on every opportunity
    would be unnecessarily expensive.

    Therefore:

        1. Fetch active opportunities
        2. Run deterministic skill ranking
        3. Select the strongest candidates
        4. Run expensive ML prediction only on the top few
        5. Return ranked results

    This gives us:

        FAST FILTERING
              ↓
        ML RE-RANKING
              ↓
        FINAL RECOMMENDATIONS
    """

    student = _get_student_profile(
        db,
        current_user,
    )

    opportunities = (
        db.query(Opportunity)
        .filter(
            Opportunity.status == "active"
        )
        .all()
    )

    if not opportunities:
        return {
            "status": "ok",
            "count": 0,
            "recommendations": [],
            "message": (
                "No active opportunities are "
                "currently available."
            ),
        }

    # --------------------------------------------------------
    # STEP 1:
    # Fast deterministic ranking
    # --------------------------------------------------------

    ranked = rank_opportunities_by_skill_fit(
        student,
        opportunities,
    )

    # Keep only the strongest candidates
    # for expensive ML inference.
    candidates = ranked[
        :max(
            ml_predictions,
            limit,
        )
    ]

    final_results: List[Dict[str, Any]] = []

    # --------------------------------------------------------
    # STEP 2:
    # ML prediction
    # --------------------------------------------------------

    for item in candidates:

        opportunity = item.get(
            "opportunity"
        )

        if opportunity is None:
            continue

        try:

            prediction = (
                generate_ml_recommendation(
                    student=student,
                    opportunity=opportunity,
                    mode=mode,
                )
            )

            # Add fast ranking score so the
            # frontend can understand the
            # two-stage recommendation process.
            prediction[
                "fast_match_score"
            ] = item.get(
                "fast_match_score",
                0,
            )

            final_results.append(
                prediction
            )

        except Exception as error:

            final_results.append({
                "opportunity_id":
                    getattr(
                        opportunity,
                        "id",
                        None,
                    ),

                "opportunity_title":
                    getattr(
                        opportunity,
                        "title",
                        None,
                    ),

                "status":
                    "prediction_error",

                "fast_match_score":
                    item.get(
                        "fast_match_score",
                        0,
                    ),

                "error":
                    str(error),
            })

    # --------------------------------------------------------
    # STEP 3:
    # Sort final results
    # --------------------------------------------------------

    def recommendation_score(
        item: Dict[str, Any]
    ) -> float:

        match_score = (
            item.get(
                "match_score",
                {},
            ).get(
                "score",
                0,
            )
            or 0
        )

        fast_score = (
            item.get(
                "fast_match_score",
                0,
            )
            or 0
        )

        return (
            float(match_score)
            * 0.7
            +
            float(fast_score)
            * 0.3
        )

    final_results.sort(
        key=recommendation_score,
        reverse=True,
    )

    final_results = (
        final_results[:limit]
    )

    return {
        "status": "ok",

        "student_id":
            student.id,

        "count":
            len(final_results),

        "mode":
            mode,

        "prediction_source": (
            "real"
            if all(
                item.get(
                    "prediction_source"
                ) == "real"
                for item in final_results
                if item.get(
                    "prediction_source"
                )
            )
            and final_results
            else "synthetic_demo"
        ),

        "recommendations":
            final_results,
    }


# ============================================================
# 4. STUDENT ML SUMMARY
# ============================================================

@router.get(
    "/student/me/summary"
)
def get_student_ml_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """
    Lightweight ML summary for the student dashboard.

    This endpoint is intended for dashboard cards.

    It does not run expensive predictions against
    every opportunity.
    """

    student = _get_student_profile(
        db,
        current_user,
    )

    skills = getattr(
        student,
        "skills",
        [],
    ) or []

    projects = getattr(
        student,
        "projects",
        [],
    ) or []

    verified_skills = sum(
        1
        for skill in skills
        if getattr(
            skill,
            "is_verified",
            False,
        )
    )

    proficiency_values = [
        float(
            getattr(
                skill,
                "proficiency_level",
                0,
            ) or 0
        )
        for skill in skills
    ]

    average_proficiency = (
        sum(proficiency_values)
        / len(proficiency_values)
        if proficiency_values
        else 0
    )

    return {
        "status": "ok",

        "student_id":
            student.id,

        "profile": {
            "cgpa":
                student.cgpa,

            "department":
                student.department,

            "year_of_study":
                student.year_of_study,

            "profile_completion":
                student.profile_completion_percentage,

            "skill_count":
                len(skills),

            "verified_skill_count":
                verified_skills,

            "average_proficiency":
                round(
                    average_proficiency,
                    2,
                ),

            "project_count":
                len(projects),
        },

        "ml_capabilities": [
            "application_outcome_prediction",
            "match_score_prediction",
            "student_clustering",
            "skill_gap_analysis",
            "personalized_opportunity_ranking",
        ],
    }