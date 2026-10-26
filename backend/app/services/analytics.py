"""Aggregation helpers for admin/faculty dashboards & reports.
All faculty-facing aggregations avoid returning any student-identifying data.
"""
from typing import List, Dict
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.skill import Skill, StudentSkill
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.application import Application
from app.models.assessment import AssessmentAttempt
from app.models.feedback import IndustryFeedback
from app.models.profile import StudentProfile


def most_demanded_skills(db: Session, limit: int = 10) -> List[Dict]:
    rows = (
        db.query(Skill.name, func.count(OpportunitySkill.id).label("cnt"))
        .join(OpportunitySkill, OpportunitySkill.skill_id == Skill.id)
        .group_by(Skill.name)
        .order_by(func.count(OpportunitySkill.id).desc())
        .limit(limit)
        .all()
    )
    return [{"label": r[0], "value": float(r[1])} for r in rows]


def opportunity_type_breakdown(db: Session) -> List[Dict]:
    rows = (
        db.query(Opportunity.opportunity_type, func.count(Opportunity.id))
        .group_by(Opportunity.opportunity_type)
        .all()
    )
    return [{"label": r[0], "value": float(r[1])} for r in rows]


def application_status_breakdown(db: Session, opportunity_ids: List[int] = None) -> List[Dict]:
    q = db.query(Application.status, func.count(Application.id))
    if opportunity_ids is not None:
        q = q.filter(Application.opportunity_id.in_(opportunity_ids))
    rows = q.group_by(Application.status).all()
    return [{"label": r[0], "value": float(r[1])} for r in rows]


def department_skill_readiness(db: Session) -> List[Dict]:
    rows = (
        db.query(StudentProfile.department, func.avg(StudentSkill.proficiency_level))
        .join(StudentSkill, StudentSkill.student_id == StudentProfile.id)
        .filter(StudentProfile.department.isnot(None))
        .group_by(StudentProfile.department)
        .all()
    )
    return [{"label": r[0], "value": round(float(r[1] or 0), 2)} for r in rows]


def student_skill_gap_summary(db: Session, limit: int = 10) -> List[Dict]:
    """Skills most frequently required but with low average student proficiency."""
    demand = (
        db.query(Skill.id, Skill.name, func.count(OpportunitySkill.id).label("demand"))
        .join(OpportunitySkill, OpportunitySkill.skill_id == Skill.id)
        .group_by(Skill.id, Skill.name)
        .subquery()
    )
    avg_level = (
        db.query(StudentSkill.skill_id, func.avg(StudentSkill.proficiency_level).label("avg_level"))
        .group_by(StudentSkill.skill_id)
        .subquery()
    )
    rows = (
        db.query(demand.c.name, demand.c.demand, avg_level.c.avg_level)
        .outerjoin(avg_level, avg_level.c.skill_id == demand.c.id)
        .order_by(demand.c.demand.desc())
        .limit(limit)
        .all()
    )
    results = []
    for name, demand_count, avg_lvl in rows:
        avg_lvl = float(avg_lvl or 0)
        gap = max(0.0, 5 - avg_lvl)
        results.append({"label": name, "value": round(gap, 2)})
    return results


def assessment_performance_summary(db: Session) -> List[Dict]:
    rows = (
        db.query(func.avg(AssessmentAttempt.score_percentage))
        .filter(AssessmentAttempt.status == "submitted")
        .scalar()
    )
    avg_score = round(float(rows or 0), 2)
    total_attempts = db.query(func.count(AssessmentAttempt.id)).filter(
        AssessmentAttempt.status == "submitted"
    ).scalar() or 0
    return [
        {"label": "Average Score", "value": avg_score},
        {"label": "Total Attempts", "value": float(total_attempts)},
    ]


def average_feedback_ratings(db: Session) -> Dict[str, float]:
    row = db.query(
        func.avg(IndustryFeedback.technical_skills_rating),
        func.avg(IndustryFeedback.communication_rating),
        func.avg(IndustryFeedback.problem_solving_rating),
        func.avg(IndustryFeedback.teamwork_rating),
        func.avg(IndustryFeedback.professionalism_rating),
    ).first()
    if not row or row[0] is None:
        return {
            "technical_skills": 0, "communication": 0, "problem_solving": 0,
            "teamwork": 0, "professionalism": 0,
        }
    return {
        "technical_skills": round(float(row[0] or 0), 2),
        "communication": round(float(row[1] or 0), 2),
        "problem_solving": round(float(row[2] or 0), 2),
        "teamwork": round(float(row[3] or 0), 2),
        "professionalism": round(float(row[4] or 0), 2),
    }


def common_recommended_skills_and_improvements(db: Session, limit: int = 10):
    feedbacks = db.query(IndustryFeedback.recommended_skills, IndustryFeedback.improvement_areas).all()
    skill_counter: Dict[str, int] = {}
    improve_counter: Dict[str, int] = {}
    for rec_skills, improve in feedbacks:
        if rec_skills:
            for token in rec_skills.split(","):
                token = token.strip()
                if token:
                    skill_counter[token] = skill_counter.get(token, 0) + 1
        if improve:
            for token in improve.split(","):
                token = token.strip()
                if token:
                    improve_counter[token] = improve_counter.get(token, 0) + 1
    top_skills = sorted(skill_counter.items(), key=lambda x: -x[1])[:limit]
    top_improve = sorted(improve_counter.items(), key=lambda x: -x[1])[:limit]
    return (
        [{"label": k, "value": float(v)} for k, v in top_skills],
        [{"label": k, "value": float(v)} for k, v in top_improve],
    )
