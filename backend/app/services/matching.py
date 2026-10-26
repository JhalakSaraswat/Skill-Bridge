"""
Explainable, rule-based skill matching engine.

For each required skill of an opportunity:
    matched_level = min(student_level, required_level)
    weighted_matched_score += matched_level * importance_weight
    weighted_required_score += required_level * importance_weight

base_match_score = (weighted_matched_score / weighted_required_score) * 100

A flat penalty is applied per fully-missing mandatory skill (student level 0),
and the score is clamped to the 0-100 range. CGPA eligibility is reported as a
separate, informational flag alongside the skill-based match score so the
computation stays fully transparent to a human reviewer.
"""
from typing import List, Dict
from sqlalchemy.orm import Session

from app.models.opportunity import Opportunity
from app.models.skill import StudentSkill
from app.models.profile import StudentProfile

MANDATORY_MISSING_PENALTY_PCT = 10  # percentage points deducted per fully missing mandatory skill


def _category_for_score(score: float) -> str:
    if score >= 75:
        return "strong"
    if score >= 50:
        return "moderate"
    return "low"


def compute_match(db: Session, student: StudentProfile, opportunity: Opportunity) -> Dict:
    student_skill_map = {
        ss.skill_id: ss for ss in
        db.query(StudentSkill).filter(StudentSkill.student_id == student.id).all()
    }

    weighted_matched_score = 0.0
    weighted_required_score = 0.0

    matched_skills: List[Dict] = []
    partially_matched_skills: List[Dict] = []
    missing_skills: List[Dict] = []
    mandatory_missing_skills: List[Dict] = []

    fully_missing_mandatory_count = 0

    required_skills = opportunity.required_skills
    if not required_skills:
        base_score = 100.0
    else:
        for req in required_skills:
            student_skill = student_skill_map.get(req.skill_id)
            student_level = student_skill.proficiency_level if student_skill else 0

            matched_level = min(student_level, req.required_level)
            weighted_matched_score += matched_level * req.importance_weight
            weighted_required_score += req.required_level * req.importance_weight

            detail = {
                "skill_id": req.skill_id,
                "skill_name": req.skill.name if req.skill else "Unknown",
                "student_level": student_level,
                "required_level": req.required_level,
                "importance_weight": req.importance_weight,
                "is_mandatory": req.is_mandatory,
            }

            if student_level == 0:
                detail["status"] = "missing"
                missing_skills.append(detail)
                if req.is_mandatory:
                    mandatory_missing_skills.append(detail)
                    fully_missing_mandatory_count += 1
            elif student_level >= req.required_level:
                detail["status"] = "matched"
                matched_skills.append(detail)
            else:
                detail["status"] = "partial"
                partially_matched_skills.append(detail)

        base_score = (
            (weighted_matched_score / weighted_required_score) * 100
            if weighted_required_score > 0 else 100.0
        )

    penalty = fully_missing_mandatory_count * MANDATORY_MISSING_PENALTY_PCT
    final_score = max(0.0, min(100.0, base_score - penalty))

    # CGPA eligibility (informational, separate from skill score)
    eligibility_reasons = []
    is_eligible = True
    if opportunity.minimum_cgpa is not None:
        if student.cgpa is None:
            is_eligible = False
            eligibility_reasons.append(
                f"CGPA not set on profile; opportunity requires minimum {opportunity.minimum_cgpa}."
            )
        elif student.cgpa < opportunity.minimum_cgpa:
            is_eligible = False
            eligibility_reasons.append(
                f"Your CGPA ({student.cgpa}) is below the minimum required ({opportunity.minimum_cgpa})."
            )

    if opportunity.allowed_departments:
        allowed = [d.strip().lower() for d in opportunity.allowed_departments.split(",") if d.strip()]
        if allowed and student.department and student.department.strip().lower() not in allowed:
            is_eligible = False
            eligibility_reasons.append(
                f"This opportunity is restricted to departments: {opportunity.allowed_departments}."
            )

    if mandatory_missing_skills:
        eligibility_reasons.append(
            f"Missing {len(mandatory_missing_skills)} mandatory skill(s): "
            + ", ".join(s['skill_name'] for s in mandatory_missing_skills)
        )

    if not eligibility_reasons:
        eligibility_reasons.append("You meet all listed eligibility criteria.")

    gap_summary_parts = []
    if mandatory_missing_skills:
        gap_summary_parts.append(
            f"{len(mandatory_missing_skills)} mandatory skill(s) missing entirely"
        )
    if partially_matched_skills:
        gap_summary_parts.append(
            f"{len(partially_matched_skills)} skill(s) below the required proficiency level"
        )
    if not gap_summary_parts:
        gap_summary_parts.append("No significant skill gaps identified")

    return {
        "opportunity_id": opportunity.id,
        "match_score": round(final_score, 2),
        "match_category": _category_for_score(final_score),
        "eligibility_status": "eligible" if is_eligible else "not_eligible",
        "eligibility_reasons": eligibility_reasons,
        "matched_skills": matched_skills,
        "partially_matched_skills": partially_matched_skills,
        "missing_skills": missing_skills,
        "mandatory_missing_skills": mandatory_missing_skills,
        "skill_gap_summary": "; ".join(gap_summary_parts) + ".",
    }
