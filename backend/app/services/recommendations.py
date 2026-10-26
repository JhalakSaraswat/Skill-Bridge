"""Rule-based recommendation engine.

Generates course/project/assessment/workshop suggestions based on skill gaps
found either from an opportunity match or a low assessment score. Kept fully
rule-based and explainable — no black-box model.
"""
from typing import Dict, List
from sqlalchemy.orm import Session

from app.models.recommendation import Recommendation
from app.models.skill import Skill

SKILL_RESOURCE_LIBRARY = {
    "sql": {
        "title": "Strengthen SQL for data roles",
        "description": "Practice joins, aggregations, subqueries, and database design by building a student-performance database project.",
        "resource_type": "project",
    },
    "power bi": {
        "title": "Build a Power BI dashboard project",
        "description": "Create an interactive dashboard from a public dataset and add it to your portfolio.",
        "resource_type": "project",
    },
    "python": {
        "title": "Take the Python Fundamentals Assessment",
        "description": "Complete the assessment to validate your Python proficiency and identify concepts requiring improvement.",
        "resource_type": "assessment",
    },
}

DEFAULT_TEMPLATE = {
    "title": "Improve your {skill} skills",
    "description": "Work through beginner-to-intermediate {skill} tutorials, then apply it in a small project to build proficiency.",
    "resource_type": "course",
}


def _resource_for_skill(skill_name: str) -> Dict:
    key = skill_name.strip().lower()
    if key in SKILL_RESOURCE_LIBRARY:
        return SKILL_RESOURCE_LIBRARY[key]
    return {
        "title": DEFAULT_TEMPLATE["title"].format(skill=skill_name),
        "description": DEFAULT_TEMPLATE["description"].format(skill=skill_name),
        "resource_type": DEFAULT_TEMPLATE["resource_type"],
    }


def _upsert_recommendation(db: Session, student_id: int, skill_id: int, skill_name: str, priority: str):
    existing = (
        db.query(Recommendation)
        .filter(
            Recommendation.student_id == student_id,
            Recommendation.skill_id == skill_id,
            Recommendation.is_completed == False,  # noqa: E712
        )
        .first()
    )
    if existing:
        return existing

    resource = _resource_for_skill(skill_name)
    rec = Recommendation(
        student_id=student_id,
        skill_id=skill_id,
        title=resource["title"],
        description=resource["description"],
        resource_type=resource["resource_type"],
        priority=priority,
    )
    db.add(rec)
    return rec


def generate_from_match(db: Session, student_id: int, match_result: Dict):
    """Create recommendations from an opportunity match result."""
    for detail in match_result.get("mandatory_missing_skills", []):
        _upsert_recommendation(db, student_id, detail["skill_id"], detail["skill_name"], "high")
    for detail in match_result.get("partially_matched_skills", []):
        _upsert_recommendation(db, student_id, detail["skill_id"], detail["skill_name"], "medium")
    for detail in match_result.get("missing_skills", []):
        if not detail["is_mandatory"]:
            _upsert_recommendation(db, student_id, detail["skill_id"], detail["skill_name"], "low")
    db.commit()


def generate_from_low_assessment(db: Session, student_id: int, skill_id: int, skill_name: str, score: float):
    """Create a recommendation when an assessment score is low (<60%)."""
    if score < 60:
        rec = _upsert_recommendation(db, student_id, skill_id, skill_name, "high")
        db.commit()
        return rec
    return None
