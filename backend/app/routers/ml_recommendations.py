
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity

from app.ml.predict import generate_ml_recommendation


router = APIRouter(
    prefix="/api/v1/students",
    tags=["ML Recommendations"]
)


@router.get("/me/ml-recommendations")
def get_ml_recommendations(
    mode: str = Query(
        default="auto",
        pattern="^(auto|real|demo)$"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """
    Generate ML-based recommendations.

    auto  = Prefer real models; fallback to demo models.
    real  = Use only real trained models.
    demo  = Use only synthetic demo models.
    """

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user.id)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    opportunities = (
        db.query(Opportunity)
        .filter(Opportunity.status == "active")
        .all()
    )

    recommendations = []
    errors = []

    for opportunity in opportunities:
        try:
            result = generate_ml_recommendation(
                profile,
                opportunity,
                mode=mode
            )

            recommendations.append(result)

        except Exception as error:
            print(
                f"ML recommendation failed for "
                f"opportunity {opportunity.id}: {error}"
            )

            errors.append({
                "opportunity_id": opportunity.id,
                "error": str(error)
            })

    recommendations.sort(
        key=lambda item: (
            item["skill_analysis"]["skill_coverage"],
            item["skill_analysis"]["mandatory_coverage"]
        ),
        reverse=True
    )

    return {
        "student_id": profile.id,
        "mode_requested": mode,
        "total_opportunities": len(opportunities),
        "successful_predictions": len(recommendations),
        "failed_predictions": len(errors),
        "recommendations": recommendations,
        "errors": errors
    }
