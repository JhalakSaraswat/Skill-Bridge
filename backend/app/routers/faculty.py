from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_faculty
from app.schemas.dashboard import FacultyDashboardResponse, ChartDataPoint
from app.services import analytics

router = APIRouter(prefix="/api/v1/faculty", tags=["Faculty"])


@router.get("/dashboard", response_model=FacultyDashboardResponse)
def faculty_dashboard(db: Session = Depends(get_db), _=Depends(require_faculty)):
    return FacultyDashboardResponse(
        department_skill_readiness=[ChartDataPoint(**d) for d in analytics.department_skill_readiness(db)],
        high_demand_skills=[ChartDataPoint(**d) for d in analytics.most_demanded_skills(db)],
        student_skill_gap_summary=[ChartDataPoint(**d) for d in analytics.student_skill_gap_summary(db)],
        assessment_performance_summary=[ChartDataPoint(**d) for d in analytics.assessment_performance_summary(db)],
        average_feedback_ratings=analytics.average_feedback_ratings(db),
    )


@router.get("/skill-trends")
def skill_trends(db: Session = Depends(get_db), _=Depends(require_faculty)):
    return {
        "most_demanded_skills": analytics.most_demanded_skills(db, limit=15),
        "department_readiness": analytics.department_skill_readiness(db),
    }


@router.get("/department-skill-gaps")
def department_skill_gaps(db: Session = Depends(get_db), _=Depends(require_faculty)):
    return {"skill_gaps": analytics.student_skill_gap_summary(db, limit=15)}


@router.get("/feedback-analytics")
def faculty_feedback_analytics(db: Session = Depends(get_db), _=Depends(require_faculty)):
    top_skills, top_improve = analytics.common_recommended_skills_and_improvements(db)
    return {
        "average_ratings": analytics.average_feedback_ratings(db),
        "common_recommended_skills": top_skills,
        "common_improvement_areas": top_improve,
    }
