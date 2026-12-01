from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.skill import Skill, StudentSkill
from app.models.opportunity import Opportunity, OpportunitySkill
from app.services.assessment_engine import get_concept_performance


# ============================================================
# STEP 8B + STEP 8C
# CONCEPT GAP + PRIORITY ENGINE
# ============================================================
#
# STEP 8B:
# Converts broad skill gaps into concept-level gaps using the
# student's actual assessment performance.
#
# STEP 8C:
# Calculates an actionable priority score for:
#   1. Skills
#   2. Concepts
#
# Priority considers:
#   - Skill gap
#   - Concept gap
#   - Opportunity demand
#   - Mandatory opportunity requirements
#   - Skill importance
#   - Assessment evidence
#
# Important:
# If assessment data does not exist, the engine DOES NOT assume
# that the student is weak.
#
# Instead:
#   status = "assessment_required"
#
# This prevents false negative recommendations.
# ============================================================


# ------------------------------------------------------------
# MASTERY THRESHOLDS
# ------------------------------------------------------------

MASTERY_THRESHOLDS = {
    "critical": 40.0,
    "weak": 60.0,
    "developing": 80.0,
}


# ------------------------------------------------------------
# PRIORITY THRESHOLDS
# ------------------------------------------------------------

PRIORITY_THRESHOLDS = {
    "critical": 80.0,
    "high": 60.0,
    "medium": 35.0,
}


def _safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely convert a value to float.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _clamp(
    value: float,
    minimum: float = 0.0,
    maximum: float = 100.0,
) -> float:
    """
    Keep a numeric value inside a defined range.
    """
    return max(
        minimum,
        min(maximum, value),
    )


def _mastery_status(mastery: float) -> str:
    """
    Convert mastery percentage into a learning status.
    """

    mastery = _clamp(mastery)

    if mastery < MASTERY_THRESHOLDS["critical"]:
        return "critical"

    if mastery < MASTERY_THRESHOLDS["weak"]:
        return "weak"

    if mastery < MASTERY_THRESHOLDS["developing"]:
        return "developing"

    return "strong"


def _priority_label(priority_score: float) -> str:
    """
    Convert a 0-100 priority score into a readable label.
    """

    priority_score = _clamp(priority_score)

    if priority_score >= PRIORITY_THRESHOLDS["critical"]:
        return "critical"

    if priority_score >= PRIORITY_THRESHOLDS["high"]:
        return "high"

    if priority_score >= PRIORITY_THRESHOLDS["medium"]:
        return "medium"

    return "low"


# ============================================================
# ASSESSMENT DATA
# ============================================================


def _assessment_mastery_for_skill(
    db: Session,
    skill_id: int,
    student_id: int,
) -> Dict[str, Dict[str, Any]]:
    """
    Aggregate concept performance across every active assessment
    belonging to the given skill.

    If a skill has multiple assessments, the same concept is merged
    using total correct / total attempts rather than averaging
    already-averaged percentages.
    """

    assessments = (
        db.query(Assessment)
        .filter(
            Assessment.skill_id == skill_id,
            Assessment.is_active.is_(True),
        )
        .all()
    )

    aggregated: Dict[str, Dict[str, Any]] = {}

    for assessment in assessments:

        performance = get_concept_performance(
            db,
            assessment.id,
            student_id,
        )

        for concept, data in performance.items():

            if concept not in aggregated:

                aggregated[concept] = {
                    "concept": concept,
                    "topic": data.get("topic"),
                    "subtopic": data.get("subtopic"),
                    "correct": 0,
                    "total": 0,
                    "assessment_count": 0,
                }

            item = aggregated[concept]

            item["correct"] += int(
                data.get("correct", 0) or 0
            )

            item["total"] += int(
                data.get("total", 0) or 0
            )

            item["assessment_count"] += 1

    # Calculate final mastery percentage.
    for item in aggregated.values():

        total = item["total"]

        item["mastery"] = round(
            (item["correct"] / total) * 100,
            2,
        ) if total else 0.0

        item["attempts"] = total

        item["status"] = _mastery_status(
            item["mastery"]
        )

    return aggregated


# ============================================================
# OPPORTUNITY REQUIREMENTS
# ============================================================


def _get_required_level_for_skill(
    db: Session,
    skill_id: int,
) -> Dict[str, Any]:
    """
    Calculate opportunity impact for a skill.

    Uses active opportunities only.

    Returns:
        required_proficiency
        opportunities_affected
        mandatory_opportunities_affected
        importance
    """

    rows = (
        db.query(OpportunitySkill, Opportunity)
        .join(
            Opportunity,
            OpportunitySkill.opportunity_id == Opportunity.id,
        )
        .filter(
            OpportunitySkill.skill_id == skill_id,
            Opportunity.status == "active",
        )
        .all()
    )

    if not rows:

        return {
            "required_proficiency": 0.0,
            "opportunities_affected": 0,
            "mandatory_opportunities_affected": 0,
            "importance": 0.0,
        }

    weighted_required = 0.0
    total_weight = 0.0

    mandatory_count = 0
    importance_sum = 0.0

    for requirement, _opportunity in rows:

        weight = max(
            1.0,
            _safe_float(
                requirement.importance_weight,
                1.0,
            ),
        )

        required_level = _safe_float(
            requirement.required_level,
            0.0,
        )

        weighted_required += (
            required_level * weight
        )

        total_weight += weight

        importance_sum += weight

        if requirement.is_mandatory:
            mandatory_count += 1

    required_proficiency = (
        weighted_required / total_weight
        if total_weight
        else 0.0
    )

    importance = (
        importance_sum / len(rows)
        if rows
        else 0.0
    )

    return {
        "required_proficiency": round(
            required_proficiency,
            2,
        ),
        "opportunities_affected": len(rows),
        "mandatory_opportunities_affected": mandatory_count,
        "importance": round(
            importance,
            2,
        ),
    }


# ============================================================
# PRIORITY CALCULATION
# ============================================================


def _calculate_skill_priority(
    current_proficiency: float,
    required_proficiency: float,
    opportunities_affected: int,
    mandatory_opportunities_affected: int,
    importance: float,
    has_assessment_data: bool,
    concept_gap_score: float = 0.0,
) -> Dict[str, Any]:
    """
    Calculate an actionable skill priority.

    Components:

    Skill Gap              -> 35%
    Opportunity Demand     -> 20%
    Mandatory Requirement  -> 15%
    Skill Importance       -> 15%
    Concept Gap             -> 15%

    If no assessment data exists, the concept component becomes
    assessment urgency rather than assumed weakness.
    """

    current_proficiency = _clamp(
        current_proficiency,
        0.0,
        5.0,
    )

    required_proficiency = _clamp(
        required_proficiency,
        0.0,
        5.0,
    )

    # --------------------------------------------------------
    # 1. Skill gap
    # --------------------------------------------------------

    raw_skill_gap = max(
        0.0,
        required_proficiency - current_proficiency,
    )

    skill_gap_score = _clamp(
        (raw_skill_gap / 5.0) * 100.0
    )

    # --------------------------------------------------------
    # 2. Opportunity demand
    #
    # We intentionally cap the influence.
    # A skill required by many opportunities should become
    # more important, but opportunity count alone must not
    # dominate the model.
    # --------------------------------------------------------

    opportunity_demand_score = _clamp(
        opportunities_affected * 5.0
    )

    # --------------------------------------------------------
    # 3. Mandatory requirement
    #
    # Every mandatory opportunity adds importance.
    # Cap at 100.
    # --------------------------------------------------------

    mandatory_score = _clamp(
        mandatory_opportunities_affected * 20.0
    )

    # --------------------------------------------------------
    # 4. Skill importance
    #
    # OpportunitySkill importance is normally 1-5.
    # --------------------------------------------------------

    importance_score = _clamp(
        (importance / 5.0) * 100.0
    )

    # --------------------------------------------------------
    # 5. Concept component
    # --------------------------------------------------------

    if has_assessment_data:

        concept_component = _clamp(
            concept_gap_score
        )

    else:

        # We do NOT assume the student is weak.
        # Instead, assessment becomes necessary because
        # we cannot determine concept-level mastery.
        concept_component = 35.0

    # --------------------------------------------------------
    # Final weighted score
    # --------------------------------------------------------

    priority_score = (
        skill_gap_score * 0.35
        + opportunity_demand_score * 0.20
        + mandatory_score * 0.15
        + importance_score * 0.15
        + concept_component * 0.15
    )

    priority_score = round(
        _clamp(priority_score),
        2,
    )

    return {
        "priority_score": priority_score,
        "priority": _priority_label(
            priority_score
        ),
        "skill_gap_score": round(
            skill_gap_score,
            2,
        ),
        "opportunity_demand_score": round(
            opportunity_demand_score,
            2,
        ),
        "mandatory_score": round(
            mandatory_score,
            2,
        ),
        "importance_score": round(
            importance_score,
            2,
        ),
        "concept_gap_score": round(
            concept_component,
            2,
        ),
    }


def _calculate_concept_priority(
    concept_gap: float,
    mastery: float,
    required_mastery: float,
    skill_priority_score: float,
    opportunities_affected: int,
    mandatory_opportunities_affected: int,
    importance: float,
) -> Dict[str, Any]:
    """
    Calculate priority for an individual concept.

    Components:

    Concept gap       -> 45%
    Skill priority    -> 25%
    Opportunity demand -> 10%
    Mandatory demand  -> 10%
    Importance        -> 10%
    """

    # Concept gap relative to required mastery.
    if required_mastery > 0:

        normalized_concept_gap = (
            concept_gap / required_mastery
        ) * 100.0

    else:

        normalized_concept_gap = max(
            0.0,
            100.0 - mastery,
        )

    normalized_concept_gap = _clamp(
        normalized_concept_gap
    )

    opportunity_score = _clamp(
        opportunities_affected * 5.0
    )

    mandatory_score = _clamp(
        mandatory_opportunities_affected * 20.0
    )

    importance_score = _clamp(
        (importance / 5.0) * 100.0
    )

    priority_score = (
        normalized_concept_gap * 0.45
        + skill_priority_score * 0.25
        + opportunity_score * 0.10
        + mandatory_score * 0.10
        + importance_score * 0.10
    )

    priority_score = round(
        _clamp(priority_score),
        2,
    )

    return {
        "priority_score": priority_score,
        "priority": _priority_label(
            priority_score
        ),
        "concept_gap_score": round(
            normalized_concept_gap,
            2,
        ),
        "opportunity_demand_score": round(
            opportunity_score,
            2,
        ),
        "mandatory_score": round(
            mandatory_score,
            2,
        ),
        "importance_score": round(
            importance_score,
            2,
        ),
    }


# ============================================================
# CONCEPT GAP FOR ONE SKILL
# ============================================================


def build_concept_gap_for_skill(
    db: Session,
    student_id: int,
    skill_id: int,
) -> Dict[str, Any]:
    """
    Build concept-level gaps for one skill.

    The student's skill-level proficiency is kept as context,
    while concept mastery comes from assessment answers.

    If there is no assessment evidence:
        status = "no_assessment_data"

    If assessment evidence exists:
        concept-level mastery is calculated normally.
    """

    skill = (
        db.query(Skill)
        .filter(
            Skill.id == skill_id
        )
        .first()
    )

    if not skill:

        return {
            "skill_id": skill_id,
            "skill": None,
            "status": "skill_not_found",
            "concepts": [],
        }

    student_skill = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id == student_id,
            StudentSkill.skill_id == skill_id,
        )
        .first()
    )

    current_proficiency = (
        _safe_float(
            student_skill.proficiency_level,
            0.0,
        )
        if student_skill
        else 0.0
    )

    opportunity_data = _get_required_level_for_skill(
        db,
        skill_id,
    )

    concept_data = _assessment_mastery_for_skill(
        db,
        skill_id,
        student_id,
    )

    required_proficiency = (
        opportunity_data[
            "required_proficiency"
        ]
    )

    required_mastery_percent = min(
        100.0,
        (required_proficiency / 5.0) * 100.0,
    )

    concepts: List[Dict[str, Any]] = []

    # --------------------------------------------------------
    # First calculate concept gaps.
    # --------------------------------------------------------

    for item in concept_data.values():

        mastery = _safe_float(
            item["mastery"]
        )

        gap_to_required = max(
            0.0,
            required_mastery_percent - mastery,
        )

        concept_status = _mastery_status(
            mastery
        )

        concepts.append({
            "concept": item["concept"],
            "topic": item["topic"],
            "subtopic": item["subtopic"],
            "mastery": mastery,
            "required_mastery": round(
                required_mastery_percent,
                2,
            ),
            "gap": round(
                gap_to_required,
                2,
            ),
            "status": concept_status,
            "attempts": item["attempts"],
            "correct": item["correct"],
            "total": item["total"],
            "assessment_count": item[
                "assessment_count"
            ],
            "needs_practice": (
                mastery < required_mastery_percent
            ),
        })

    # --------------------------------------------------------
    # Calculate average concept gap.
    #
    # This is used for skill-level priority.
    # --------------------------------------------------------

    if concepts:

        concept_gap_score = (
            sum(
                concept["gap"]
                for concept in concepts
            )
            / len(concepts)
        )

        # Convert concept gap to a 0-100 score
        # relative to required mastery.
        if required_mastery_percent > 0:

            concept_gap_score = (
                concept_gap_score
                / required_mastery_percent
            ) * 100.0

        concept_gap_score = _clamp(
            concept_gap_score
        )

    else:

        concept_gap_score = 0.0

    has_assessment_data = bool(
        concept_data
    )

    # --------------------------------------------------------
    # Calculate skill priority.
    # --------------------------------------------------------

    skill_priority = _calculate_skill_priority(
        current_proficiency=current_proficiency,
        required_proficiency=required_proficiency,
        opportunities_affected=opportunity_data[
            "opportunities_affected"
        ],
        mandatory_opportunities_affected=(
            opportunity_data[
                "mandatory_opportunities_affected"
            ]
        ),
        importance=opportunity_data[
            "importance"
        ],
        has_assessment_data=has_assessment_data,
        concept_gap_score=concept_gap_score,
    )

    # --------------------------------------------------------
    # Add concept-level priorities.
    # --------------------------------------------------------

    for concept in concepts:

        concept_priority = _calculate_concept_priority(
            concept_gap=concept["gap"],
            mastery=concept["mastery"],
            required_mastery=concept[
                "required_mastery"
            ],
            skill_priority_score=skill_priority[
                "priority_score"
            ],
            opportunities_affected=(
                opportunity_data[
                    "opportunities_affected"
                ]
            ),
            mandatory_opportunities_affected=(
                opportunity_data[
                    "mandatory_opportunities_affected"
                ]
            ),
            importance=opportunity_data[
                "importance"
            ],
        )

        concept.update(
            concept_priority
        )

    # --------------------------------------------------------
    # Sort concepts.
    #
    # Highest priority first.
    # --------------------------------------------------------

    concepts.sort(
        key=lambda item: (
            -item["priority_score"],
            item["mastery"],
            -item["total"],
        )
    )

    # --------------------------------------------------------
    # Determine skill status.
    # --------------------------------------------------------

    if not concept_data:

        status = "no_assessment_data"

    elif concepts and any(
        concept["needs_practice"]
        for concept in concepts
    ):

        status = "concept_gaps_found"

    else:

        status = "concepts_mastered"

    # --------------------------------------------------------
    # Assessment recommendation.
    # --------------------------------------------------------

    if not has_assessment_data:

        assessment_recommendation = {
            "required": True,
            "reason": (
                "No assessment evidence is available "
                "for this skill. Run a diagnostic "
                "assessment before making concept-level "
                "learning recommendations."
            ),
        }

    else:

        assessment_recommendation = {
            "required": False,
            "reason": (
                "Assessment evidence is available "
                "for concept-level analysis."
            ),
        }

    return {
        "skill_id": skill.id,
        "skill": skill.name,

        "current_proficiency": round(
            current_proficiency,
            2,
        ),

        "required_proficiency": (
            required_proficiency
        ),

        "skill_gap": round(
            max(
                0.0,
                required_proficiency
                - current_proficiency,
            ),
            2,
        ),

        "required_mastery_percent": round(
            required_mastery_percent,
            2,
        ),

        "opportunities_affected": (
            opportunity_data[
                "opportunities_affected"
            ]
        ),

        "mandatory_opportunities_affected": (
            opportunity_data[
                "mandatory_opportunities_affected"
            ]
        ),

        "importance": (
            opportunity_data[
                "importance"
            ]
        ),

        "status": status,

        "assessment_data_available": (
            has_assessment_data
        ),

        "assessment_recommendation": (
            assessment_recommendation
        ),

        # STEP 8C
        "priority_score": skill_priority[
            "priority_score"
        ],

        "priority": skill_priority[
            "priority"
        ],

        "priority_breakdown": {
            "skill_gap_score": skill_priority[
                "skill_gap_score"
            ],
            "opportunity_demand_score": (
                skill_priority[
                    "opportunity_demand_score"
                ]
            ),
            "mandatory_score": skill_priority[
                "mandatory_score"
            ],
            "importance_score": skill_priority[
                "importance_score"
            ],
            "concept_gap_score": skill_priority[
                "concept_gap_score"
            ],
        },

        "concepts": concepts,
    }


# ============================================================
# COMPLETE STUDENT CONCEPT GAP REPORT
# ============================================================


def build_student_concept_gap_report(
    db: Session,
    student_id: int,
) -> Dict[str, Any]:
    """
    Build the complete concept-gap + priority report
    for a student.

    Only skills required by at least one active opportunity
    or already owned by the student are considered.

    Skills without assessment evidence are still returned.

    They are marked:
        status = "no_assessment_data"

    and:
        assessment_recommendation.required = True

    They are NOT automatically classified as weak.
    """

    # --------------------------------------------------------
    # Skills required by active opportunities
    # --------------------------------------------------------

    required_skill_ids = {
        row[0]
        for row in (
            db.query(
                OpportunitySkill.skill_id
            )
            .join(
                Opportunity,
                OpportunitySkill.opportunity_id
                == Opportunity.id,
            )
            .filter(
                Opportunity.status == "active",
            )
            .distinct()
            .all()
        )
    }

    # --------------------------------------------------------
    # Skills already owned by student
    # --------------------------------------------------------

    student_skill_ids = {
        row[0]
        for row in (
            db.query(
                StudentSkill.skill_id
            )
            .filter(
                StudentSkill.student_id
                == student_id,
            )
            .distinct()
            .all()
        )
    }

    # --------------------------------------------------------
    # Union of required + owned skills
    # --------------------------------------------------------

    skill_ids = sorted(
        required_skill_ids
        | student_skill_ids
    )

    skill_reports = []

    concept_gap_count = 0
    critical_concept_count = 0
    weak_concept_count = 0

    # --------------------------------------------------------
    # Build each skill report.
    # --------------------------------------------------------

    for skill_id in skill_ids:

        report = build_concept_gap_for_skill(
            db,
            student_id,
            skill_id,
        )

        skill_reports.append(
            report
        )

        for concept in report["concepts"]:

            if concept["needs_practice"]:
                concept_gap_count += 1

            if concept["status"] == "critical":
                critical_concept_count += 1

            elif concept["status"] == "weak":
                weak_concept_count += 1

    # --------------------------------------------------------
    # Sort skills by priority.
    #
    # This is the major STEP 8C output.
    #
    # Highest priority appears first.
    # --------------------------------------------------------

    skill_reports.sort(
        key=lambda item: (
            -item.get(
                "priority_score",
                0.0,
            ),
            0
            if item["status"]
            == "concept_gaps_found"
            else 1
            if item["status"]
            == "no_assessment_data"
            else 2,
        )
    )

    # --------------------------------------------------------
    # Summary statistics
    # --------------------------------------------------------

    skills_with_concept_gaps = sum(
        1
        for item in skill_reports
        if item["status"]
        == "concept_gaps_found"
    )

    skills_without_assessment_data = sum(
        1
        for item in skill_reports
        if item["status"]
        == "no_assessment_data"
    )

    skills_with_assessment_data = sum(
        1
        for item in skill_reports
        if item[
            "assessment_data_available"
        ]
    )

    critical_skill_count = sum(
        1
        for item in skill_reports
        if item["priority"]
        == "critical"
    )

    high_priority_skill_count = sum(
        1
        for item in skill_reports
        if item["priority"]
        == "high"
    )

    # --------------------------------------------------------
    # Top priorities
    # --------------------------------------------------------

    top_skill_priorities = []

    for item in skill_reports[:10]:

        top_skill_priorities.append({
            "skill_id": item["skill_id"],
            "skill": item["skill"],
            "priority_score": item[
                "priority_score"
            ],
            "priority": item[
                "priority"
            ],
            "status": item[
                "status"
            ],
            "skill_gap": item[
                "skill_gap"
            ],
            "opportunities_affected": item[
                "opportunities_affected"
            ],
        })

    # --------------------------------------------------------
    # Return complete report.
    # --------------------------------------------------------

    return {
        "student_id": student_id,

        "total_skills_analyzed": len(
            skill_reports
        ),

        "skills_with_concept_gaps": (
            skills_with_concept_gaps
        ),

        "skills_without_assessment_data": (
            skills_without_assessment_data
        ),

        "skills_with_assessment_data": (
            skills_with_assessment_data
        ),

        "concept_gap_count": (
            concept_gap_count
        ),

        "critical_concept_count": (
            critical_concept_count
        ),

        "weak_concept_count": (
            weak_concept_count
        ),

        "critical_skill_count": (
            critical_skill_count
        ),

        "high_priority_skill_count": (
            high_priority_skill_count
        ),

        "top_skill_priorities": (
            top_skill_priorities
        ),

        "skills": skill_reports,
    }