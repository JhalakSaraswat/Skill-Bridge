
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student

from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity

from app.ml.predict import generate_ml_recommendation


router = APIRouter(
    prefix="/api/v1/students",
    tags=["ML Recommendations"],
)


@router.get("/me/ml-recommendations")
def get_ml_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    """
    Generate ML-based opportunity recommendations
    for the currently authenticated student.
    """

    # Retrieve the logged-in student's profile.
    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user.id)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found. Please complete your profile.",
        )

    # Retrieve active opportunities.
    opportunities = (
        db.query(Opportunity)
        .filter(Opportunity.status == "active")
        .all()
    )

    if not opportunities:
        return {
            "student_id": profile.id,
            "total_opportunities": 0,
            "recommendations": [],
            "message": "No active opportunities are currently available.",
        }

    recommendations = []

    for opportunity in opportunities:
        try:
            result = generate_ml_recommendation(
                profile,
                opportunity,
            )

            recommendations.append(result)

        except Exception as error:
            # Log the opportunity failure without exposing
            # internal exception details to the API user.
            print(
                f"ML prediction failed for opportunity "
                f"{opportunity.id}: {error}"
            )

    # Sort by skill coverage as a transparent fallback
    # when ML models are not yet trained.
    recommendations.sort(
        key=lambda item: (
            item["skill_analysis"]["skill_coverage"],
            item["skill_analysis"]["mandatory_coverage"],
        ),
        reverse=True,
    )

    return {
        "student_id": profile.id,
        "total_opportunities": len(opportunities),
        "successful_predictions": len(recommendations),
        "recommendations": recommendations,
    }
