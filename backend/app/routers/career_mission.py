from collections import defaultdict
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.opportunity import Opportunity

from app.ml.predict import generate_ml_recommendation
from app.ml.career_resources import build_skill_learning_plan


router = APIRouter(
    prefix="/api/v1/students",
    tags=["Career Mission"]
)


# ============================================================
# CAREER PATHS
# ============================================================

CAREER_PATHS = {
    "ai_ml": {
        "name": "AI / ML Engineer",
        "keywords": [
            "ai",
            "machine learning",
            "ml",
            "data science",
            "deep learning",
            "python",
            "tensorflow",
            "pytorch",
        ],
    },

    "backend": {
        "name": "Backend Engineer",
        "keywords": [
            "backend",
            "fastapi",
            "django",
            "flask",
            "api",
            "rest",
            "python",
            "java",
            "node",
            "sql",
        ],
    },

    "full_stack": {
        "name": "Full Stack Developer",
        "keywords": [
            "full stack",
            "frontend",
            "backend",
            "react",
            "javascript",
            "html",
            "css",
            "node",
        ],
    },

    "data": {
        "name": "Data / Analytics Engineer",
        "keywords": [
            "data",
            "analytics",
            "sql",
            "pandas",
            "numpy",
            "statistics",
            "data science",
            "power bi",
            "tableau",
        ],
    },

    "cybersecurity": {
        "name": "Cybersecurity Engineer",
        "keywords": [
            "cyber",
            "security",
            "cybersecurity",
            "network security",
            "ethical hacking",
            "linux",
            "penetration testing",
        ],
    },

    "cloud": {
        "name": "Cloud / DevOps Engineer",
        "keywords": [
            "cloud",
            "devops",
            "aws",
            "docker",
            "kubernetes",
            "deployment",
            "linux",
            "ci/cd",
        ],
    },

    "uiux": {
        "name": "UI / UX Designer",
        "keywords": [
            "ui",
            "ux",
            "design",
            "figma",
            "product design",
            "wireframe",
            "prototype",
        ],
    },
}


# ============================================================
# HELPERS
# ============================================================

def _normalize(value) -> str:
    if value is None:
        return ""

    return str(value).strip().lower()


def _safe_float(value, default=0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# ============================================================
# STUDENT SKILLS
# ============================================================

def _get_student_skills(profile) -> List[Dict]:
    """
    Extract student skills safely.

    Does not assume every StudentSkill record contains
    optional fields.
    """

    result = []

    skills = getattr(profile, "skills", None)

    if not skills:
        return result

    for student_skill in skills:

        skill = getattr(student_skill, "skill", None)

        if not skill:
            continue

        skill_name = getattr(skill, "name", None)

        if not skill_name:
            continue

        proficiency = _safe_float(
            getattr(
                student_skill,
                "proficiency_level",
                1
            ),
            1
        )

        verified = bool(
            getattr(
                student_skill,
                "is_verified",
                False
            )
        )

        result.append({
            "skill": skill_name,
            "normalized_skill": _normalize(skill_name),
            "proficiency": round(
                max(0, min(5, proficiency)),
                2
            ),
            "verified": verified,
        })

    return result


# ============================================================
# ASSESSMENTS
# ============================================================

def _get_assessment_average(profile) -> float:

    attempts = getattr(
        profile,
        "assessment_attempts",
        None
    )

    if not attempts:
        return 0.0

    scores = []

    for attempt in attempts:

        status = _normalize(
            getattr(
                attempt,
                "status",
                ""
            )
        )

        score = getattr(
            attempt,
            "score_percentage",
            None
        )

        if score is None:
            continue

        if status in {
            "completed",
            "passed",
            "submitted",
            ""
        }:

            scores.append(
                _safe_float(score)
            )

    if not scores:
        return 0.0

    return round(
        sum(scores) / len(scores),
        1
    )


# ============================================================
# PROJECTS
# ============================================================

def _get_project_count(profile) -> int:

    projects = getattr(
        profile,
        "projects",
        None
    )

    if projects is None:
        return 0

    try:
        return len(projects)
    except TypeError:
        return 0


# ============================================================
# CAREER PATH
# ============================================================

def _determine_career_path(
    profile,
    student_skills: List[Dict]
) -> Dict:

    preferred_role = _normalize(
        getattr(
            profile,
            "preferred_role",
            ""
        )
    )

    text = preferred_role

    for item in student_skills:

        text += " " + _normalize(
            item["skill"]
        )

    best_path = None
    best_score = 0

    for path_id, path in CAREER_PATHS.items():

        score = 0

        for keyword in path["keywords"]:

            if keyword in text:
                score += 1

        if score > best_score:

            best_score = score
            best_path = path_id

    if best_path is None:
        best_path = "full_stack"

    confidence = min(
        95,
        50 + best_score * 10
    )

    return {
        "id": best_path,
        "name": CAREER_PATHS[best_path]["name"],
        "confidence": confidence,
    }


# ============================================================
# SKILL COVERAGE
# ============================================================

def _calculate_skill_coverage(
    profile,
    opportunity
) -> Dict:

    student_skill_map = {}

    for item in _get_student_skills(profile):

        student_skill_map[
            _normalize(item["skill"])
        ] = item

    required = getattr(
        opportunity,
        "required_skills",
        []
    ) or []

    matched = []
    missing = []
    mandatory_missing = []

    weighted_total = 0
    weighted_matched = 0

    mandatory_total = 0
    mandatory_matched = 0

    for requirement in required:

        skill = getattr(
            requirement,
            "skill",
            None
        )

        if not skill:
            continue

        skill_name = getattr(
            skill,
            "name",
            None
        )

        if not skill_name:
            continue

        normalized = _normalize(
            skill_name
        )

        required_level = _safe_int(
            getattr(
                requirement,
                "required_level",
                1
            ),
            1
        )

        weight = max(
            1,
            _safe_int(
                getattr(
                    requirement,
                    "importance_weight",
                    1
                ),
                1
            )
        )

        is_mandatory = bool(
            getattr(
                requirement,
                "is_mandatory",
                False
            )
        )

        weighted_total += weight

        if is_mandatory:
            mandatory_total += 1

        student_skill = student_skill_map.get(
            normalized
        )

        if student_skill:

            proficiency = student_skill[
                "proficiency"
            ]

            strength = min(
                proficiency /
                max(required_level, 1),
                1
            )

            weighted_matched += (
                weight * strength
            )

            is_strong = (
                proficiency >= required_level
            )

            matched.append({
                "skill": skill_name,
                "student_proficiency": round(
                    proficiency,
                    2
                ),
                "required_level": required_level,
                "verified": student_skill[
                    "verified"
                ],
                "status": (
                    "strong"
                    if is_strong
                    else "needs_improvement"
                ),
            })

            if is_mandatory and is_strong:
                mandatory_matched += 1

            elif is_mandatory and not is_strong:
                mandatory_missing.append(
                    skill_name
                )

        else:

            missing.append({
                "skill": skill_name,
                "required_level": required_level,
                "importance_weight": weight,
                "mandatory": is_mandatory,
            })

            if is_mandatory:
                mandatory_missing.append(
                    skill_name
                )

    skill_count = (
        len(matched) +
        len(missing)
    )

    if skill_count:

        coverage = (
            len(matched) /
            skill_count
        ) * 100

    else:

        coverage = 0

    if weighted_total:

        weighted_coverage = (
            weighted_matched /
            weighted_total
        ) * 100

    else:

        weighted_coverage = 0

    if mandatory_total:

        mandatory_coverage = (
            mandatory_matched /
            mandatory_total
        ) * 100

    else:

        mandatory_coverage = 100

    return {
        "required_skill_count": skill_count,

        "matched_skill_count": len(
            matched
        ),

        "missing_skill_count": len(
            missing
        ),

        "skill_coverage": round(
            coverage,
            1
        ),

        "weighted_skill_match": round(
            weighted_coverage,
            1
        ),

        "mandatory_coverage": round(
            mandatory_coverage,
            1
        ),

        "matched_skills": matched,

        "missing_skills": missing,

        "mandatory_missing_skills":
            mandatory_missing,
    }


# ============================================================
# READINESS
# ============================================================

def _calculate_readiness(
    profile,
    opportunity_results: List[Dict],
    assessment_average: float,
    project_count: int
) -> float:

    profile_completion = _safe_float(
        getattr(
            profile,
            "profile_completion_percentage",
            0
        )
    )

    profile_completion = max(
        0,
        min(100, profile_completion)
    )

    skill_scores = []

    for item in _get_student_skills(
        profile
    ):

        skill_scores.append(
            min(
                item["proficiency"] / 5,
                1
            ) * 100
        )

    skill_readiness = (
        sum(skill_scores) /
        len(skill_scores)
        if skill_scores
        else 0
    )

    if opportunity_results:

        opportunity_readiness = (
            sum(
                item["skill_analysis"][
                    "weighted_skill_match"
                ]
                for item in opportunity_results
            )
            /
            len(opportunity_results)
        )

    else:

        opportunity_readiness = 0

    project_component = min(
        project_count * 12,
        100
    )

    readiness = (

        profile_completion * 0.15

        +

        skill_readiness * 0.25

        +

        opportunity_readiness * 0.30

        +

        assessment_average * 0.20

        +

        project_component * 0.10
    )

    return round(
        max(
            0,
            min(100, readiness)
        ),
        1
    )


# ============================================================
# READINESS LABEL
# ============================================================

def _readiness_label(
    readiness: float
) -> str:

    if readiness < 35:
        return "Foundation Stage"

    if readiness < 50:
        return "Building Stage"

    if readiness < 65:
        return "Developing Stage"

    if readiness < 80:
        return "Opportunity Ready"

    if readiness < 90:
        return "Highly Competitive"

    return "Elite Readiness"


# ============================================================
# BOTTLENECK ENGINE
# ============================================================

def _build_bottlenecks(
    profile,
    opportunities: List[Opportunity],
    opportunity_results: List[Dict]
) -> List[Dict]:

    student_skill_map = {
        _normalize(item["skill"]): item
        for item in _get_student_skills(
            profile
        )
    }

    affected_opportunities = defaultdict(set)
    required_levels = defaultdict(list)
    mandatory_counts = defaultdict(int)

    for opportunity in opportunities:

        required_skills = getattr(
            opportunity,
            "required_skills",
            []
        ) or []

        for requirement in required_skills:

            skill = getattr(
                requirement,
                "skill",
                None
            )

            if not skill:
                continue

            skill_name = getattr(
                skill,
                "name",
                None
            )

            if not skill_name:
                continue

            normalized = _normalize(
                skill_name
            )

            required_level = _safe_int(
                getattr(
                    requirement,
                    "required_level",
                    1
                ),
                1
            )

            is_mandatory = bool(
                getattr(
                    requirement,
                    "is_mandatory",
                    False
                )
            )

            student_skill = student_skill_map.get(
                normalized
            )

            student_proficiency = (
                student_skill["proficiency"]
                if student_skill
                else 0
            )

            if (
                student_skill is None
                or student_proficiency < required_level
            ):

                affected_opportunities[
                    skill_name
                ].add(opportunity.id)

                required_levels[
                    skill_name
                ].append(required_level)

                if is_mandatory:
                    mandatory_counts[
                        skill_name
                    ] += 1

    bottlenecks = []

    for skill, opportunity_ids in (
        affected_opportunities.items()
    ):

        normalized = _normalize(
            skill
        )

        student_skill = (
            student_skill_map.get(
                normalized
            )
        )

        proficiency = (
            student_skill["proficiency"]
            if student_skill
            else 0
        )

        opportunity_count = len(
            opportunity_ids
        )

        average_required_level = (
            sum(
                required_levels[skill]
            )
            /
            max(
                len(
                    required_levels[skill]
                ),
                1
            )
        )

        gap = max(
            0,
            average_required_level -
            proficiency
        )

        mandatory_count = (
            mandatory_counts.get(
                skill,
                0
            )
        )

        # This is an estimate for prioritization,
        # NOT a guarantee of selection improvement.
        estimated_impact = min(
            20,
            (
                opportunity_count * 1.5
                +
                gap * 2
                +
                mandatory_count * 1.5
            )
        )

        learning_plan = (
            build_skill_learning_plan(
                skill_name=skill,
                proficiency=proficiency,
                opportunity_count=(
                    opportunity_count
                ),
                estimated_impact=(
                    estimated_impact
                )
            )
        )

        bottlenecks.append({

            "skill": skill,

            "current_proficiency":
                round(
                    proficiency,
                    2
                ),

            "opportunities_affected":
                opportunity_count,

            "mandatory_opportunities_affected":
                mandatory_count,

            "average_required_level":
                round(
                    average_required_level,
                    2
                ),

            "gap_severity":
                round(
                    gap,
                    2
                ),

            "estimated_opportunity_impact":
                round(
                    estimated_impact,
                    1
                ),

            "priority_score":
                round(
                    (
                        opportunity_count * 2
                        +
                        gap * 3
                        +
                        mandatory_count * 2
                    ),
                    2
                ),

            "why_it_matters": (
                f"{opportunity_count} active "
                f"opportunities currently "
                f"require or value {skill}."
            ),

            "learning_plan":
                learning_plan,
        })

    bottlenecks.sort(
        key=lambda item: (
            item["priority_score"],
            item["opportunities_affected"],
            item["gap_severity"],
        ),
        reverse=True
    )

    return bottlenecks[:8]


# ============================================================
# NEXT BEST ACTION
# ============================================================

def _build_next_action(
    bottlenecks: List[Dict],
    readiness: float,
    opportunity_results: List[Dict]
) -> Dict:

    if bottlenecks:

        top = bottlenecks[0]

        return {

            "title": (
                f"Fix your biggest "
                f"bottleneck: "
                f"{top['skill']}"
            ),

            "reason": top[
                "why_it_matters"
            ],

            "action": (
                "Study the recommended "
                "resources, solve the "
                "personalized practice "
                "problems, then complete "
                "an assessment."
            ),

            "skill": top[
                "skill"
            ],

            "estimated_impact":
                top[
                    "estimated_opportunity_impact"
                ],

            "priority_score":
                top[
                    "priority_score"
                ],
        }

    if readiness < 60:

        return {

            "title":
                "Build stronger evidence",

            "reason": (
                "Your profile needs "
                "more demonstrated "
                "skills and project "
                "evidence."
            ),

            "action": (
                "Complete a project "
                "that demonstrates "
                "multiple target skills."
            ),

            "skill": None,

            "estimated_impact": 0,

            "priority_score": 0,
        }

    if opportunity_results:

        best = opportunity_results[0]

        return {

            "title": (
                "Attack your strongest "
                f"opportunity: "
                f"{best['title']}"
            ),

            "reason": (
                f"You currently have "
                f"{best['skill_analysis']['skill_coverage']}% "
                "skill coverage for "
                "this opportunity."
            ),

            "action": (
                "Review the opportunity, "
                "tailor your evidence, "
                "and prepare your "
                "application."
            ),

            "skill": None,

            "estimated_impact": 0,

            "priority_score": 0,
        }

    return {

        "title":
            "Complete your profile",

        "reason":
            "More profile data will "
            "improve personalization.",

        "action": (
            "Add skills, projects, "
            "assessments and career "
            "preferences."
        ),

        "skill": None,

        "estimated_impact": 0,

        "priority_score": 0,
    }


# ============================================================
# ADAPTIVE ROADMAP
# ============================================================

def _build_roadmap(
    career_path: Dict,
    bottlenecks: List[Dict],
    opportunity_results: List[Dict],
    project_count: int,
    readiness: float
) -> List[Dict]:

    roadmap = []

    # ========================================================
    # PHASE 1 — SKILL GAP
    # ========================================================

    if bottlenecks:

        top = bottlenecks[0]

        learning_plan = (
            top.get(
                "learning_plan",
                {}
            )
        )

        roadmap.append({

            "phase": 1,

            "title":
                "Fix Your Biggest Bottleneck",

            "status":
                "active",

            "goal": (
                f"Improve {top['skill']} "
                "enough to unlock "
                "more opportunities."
            ),

            "primary_skill":
                top["skill"],

            "current_proficiency":
                top["current_proficiency"],

            "required_level":
                top["average_required_level"],

            "gap":
                top["gap_severity"],

            "opportunities_affected":
                top[
                    "opportunities_affected"
                ],

            "actions": [

                "Study the recommended "
                "learning resources",

                "Learn the weak concepts",

                "Solve personalized "
                "practice problems",

                "Complete a skill "
                "assessment",

            ],

            "learning_resources":
                learning_plan.get(
                    "resources",
                    []
                ),

            "practice":
                learning_plan.get(
                    "practice",
                    []
                ),

            "estimated_impact":
                top[
                    "estimated_opportunity_impact"
                ],
        })

    else:

        roadmap.append({

            "phase": 1,

            "title":
                "Strengthen Your Core",

            "status":
                "active",

            "goal":
                "Build stronger foundations "
                "for your target career.",

            "actions": [

                "Review your core skills",

                "Complete targeted practice",

                "Take a skill assessment",

            ],

            "primary_skill": None,

            "estimated_impact": 0,
        })

    # ========================================================
    # PHASE 2 — PROJECT
    # ========================================================

    roadmap.append({

        "phase": 2,

        "title":
            "Build Proof",

        "status": (
            "next"
            if project_count == 0
            else "in_progress"
        ),

        "goal": (
            f"Build project evidence "
            f"for the "
            f"{career_path['name']} "
            "career path."
        ),

        "actions": [

            "Build one "
            "portfolio-quality project",

            "Use at least two target "
            "skills",

            "Deploy or demonstrate "
            "the project",

            "Document architecture "
            "and results",

        ],

        "primary_skill": (
            bottlenecks[0]["skill"]
            if bottlenecks
            else None
        ),

        "estimated_impact": 0,
    })

    # ========================================================
    # PHASE 3 — ASSESSMENT
    # ========================================================

    roadmap.append({

        "phase": 3,

        "title":
            "Prove Your Readiness",

        "status": (
            "next"
            if readiness < 70
            else "ready"
        ),

        "goal":
            "Convert knowledge into "
            "measurable evidence.",

        "actions": [

            "Take skill assessments",

            "Improve weak assessment "
            "areas",

            "Complete coding practice",

            "Maintain verified "
            "skill evidence",

        ],

        "primary_skill": None,

        "estimated_impact": 0,
    })

    # ========================================================
    # PHASE 4 — OPPORTUNITY GRAPH
    # ========================================================

    best_opportunities = []

    for item in opportunity_results[:5]:

        best_opportunities.append({

            "opportunity_id":
                item["opportunity_id"],

            "title":
                item["title"],

            "match_score":
                item["match_score"],

            "match_tier":
                item["match_tier"],

            "skill_coverage":
                item[
                    "skill_analysis"
                ]["skill_coverage"],

            "weighted_skill_match":
                item[
                    "skill_analysis"
                ]["weighted_skill_match"],

            "mandatory_coverage":
                item[
                    "skill_analysis"
                ]["mandatory_coverage"],

            "missing_skills":
                item[
                    "skill_analysis"
                ]["missing_skills"],

        })

    roadmap.append({

        "phase": 4,

        "title":
            "Attack the Opportunity Graph",

        "status": (
            "ready"
            if opportunity_results
            else "waiting"
        ),

        "goal": (
            "Target opportunities "
            "where your current "
            "profile has the "
            "strongest fit."
        ),

        "actions": [

            "Prioritize high-fit "
            "opportunities",

            "Improve missing "
            "mandatory skills",

            "Tailor project evidence",

            "Apply strategically",

        ],

        "top_opportunities":
            best_opportunities,

        "primary_skill": None,

        "estimated_impact": 0,
    })

    # ========================================================
    # PHASE 5 — CONTINUOUS LOOP
    # ========================================================

    roadmap.append({

        "phase": 5,

        "title":
            "Continuous Improvement",

        "status":
            "future",

        "goal": (
            "Continuously recalculate "
            "your career position "
            "as your profile changes."
        ),

        "actions": [

            "Add newly learned skills",

            "Complete projects",

            "Record assessment results",

            "Track applications",

            "Recalculate your roadmap",

        ],

        "primary_skill": None,

        "estimated_impact": 0,
    })

    return roadmap


# ============================================================
# ENDPOINT
# ============================================================

@router.get(
    "/me/career-mission"
)
def get_career_mission(

    mode: str = Query(
        default="demo",
        pattern="^(auto|real|demo)$"
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_student
    ),
):

    # ========================================================
    # STUDENT PROFILE
    # ========================================================

    profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id ==
            current_user.id
        )
        .first()
    )

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    # ========================================================
    # ACTIVE OPPORTUNITIES
    # ========================================================

    opportunities = (
        db.query(Opportunity)
        .filter(
            Opportunity.status == "active"
        )
        .all()
    )

    opportunity_results = []
    prediction_errors = []

    # ========================================================
    # OPPORTUNITY INTELLIGENCE
    # ========================================================

    for opportunity in opportunities:

        try:

            prediction = (
                generate_ml_recommendation(
                    profile,
                    opportunity,
                    mode=mode
                )
            )

            skill_analysis = (
                _calculate_skill_coverage(
                    profile,
                    opportunity
                )
            )

            regression_score = (
                prediction
                .get("regression", {})
                .get(
                    "predicted_match_score",
                    0
                )
            )

            regression_score = max(
                0,
                min(
                    100,
                    _safe_float(
                        regression_score
                    )
                )
            )

            # ------------------------------------------------
            # FINAL MATCH SCORE
            # ------------------------------------------------
            #
            # Skill fit = strongest factor
            # ML regression = additional signal
            #
            # Mandatory skill coverage gets
            # an additional protection layer.
            # ------------------------------------------------

            base_match = (

                skill_analysis[
                    "weighted_skill_match"
                ] * 0.60

                +

                regression_score * 0.40
            )

            mandatory_coverage = (
                skill_analysis[
                    "mandatory_coverage"
                ]
            )

            # If mandatory requirements are
            # significantly missing, don't allow
            # the opportunity to appear
            # artificially high.

            if mandatory_coverage < 50:

                base_match *= 0.70

            elif mandatory_coverage < 75:

                base_match *= 0.85

            match_score = round(
                max(
                    0,
                    min(
                        100,
                        base_match
                    )
                ),
                1
            )

            if match_score >= 75:

                match_tier = "High Fit"

            elif match_score >= 55:

                match_tier = "Good Fit"

            elif match_score >= 35:

                match_tier = "Potential Fit"

            else:

                match_tier = (
                    "Needs Improvement"
                )

            opportunity_results.append({

                "opportunity_id":
                    opportunity.id,

                "title":
                    opportunity.title,

                "opportunity_type":
                    getattr(
                        opportunity,
                        "opportunity_type",
                        None
                    ),

                "location":
                    getattr(
                        opportunity,
                        "location",
                        None
                    ),

                "work_mode":
                    getattr(
                        opportunity,
                        "work_mode",
                        None
                    ),

                "minimum_cgpa":
                    getattr(
                        opportunity,
                        "minimum_cgpa",
                        None
                    ),

                "match_score":
                    match_score,

                "match_tier":
                    match_tier,

                "skill_analysis":
                    skill_analysis,

                "ml":
                    prediction,
            })

        except Exception as error:

            print(
                "[CareerMission] "
                f"Opportunity "
                f"{opportunity.id} "
                f"failed: {error}"
            )

            prediction_errors.append({

                "opportunity_id":
                    opportunity.id,

                "error":
                    str(error),
            })

    # ========================================================
    # SORT OPPORTUNITIES
    # ========================================================

    opportunity_results.sort(
        key=lambda item: (

            item["match_score"],

            item[
                "skill_analysis"
            ]["mandatory_coverage"],

            item[
                "skill_analysis"
            ]["weighted_skill_match"],

            item[
                "skill_analysis"
            ]["skill_coverage"],
        ),

        reverse=True
    )

    # ========================================================
    # STUDENT SNAPSHOT
    # ========================================================

    student_skills = (
        _get_student_skills(
            profile
        )
    )

    assessment_average = (
        _get_assessment_average(
            profile
        )
    )

    project_count = (
        _get_project_count(
            profile
        )
    )

    # ========================================================
    # CAREER PATH
    # ========================================================

    career_path = (
        _determine_career_path(
            profile,
            student_skills
        )
    )

    # ========================================================
    # READINESS
    # ========================================================

    readiness = (
        _calculate_readiness(
            profile,
            opportunity_results,
            assessment_average,
            project_count
        )
    )

    # ========================================================
    # BOTTLENECKS
    # ========================================================

    bottlenecks = (
        _build_bottlenecks(
            profile,
            opportunities,
            opportunity_results
        )
    )

    # ========================================================
    # NEXT BEST ACTION
    # ========================================================

    next_best_action = (
        _build_next_action(
            bottlenecks,
            readiness,
            opportunity_results
        )
    )

    # ========================================================
    # ROADMAP
    # ========================================================

    roadmap = (
        _build_roadmap(
            career_path=career_path,
            bottlenecks=bottlenecks,
            opportunity_results=(
                opportunity_results
            ),
            project_count=project_count,
            readiness=readiness
        )
    )

    # ========================================================
    # OPPORTUNITY LANDSCAPE
    # ========================================================

    high_fit = [
        item
        for item in opportunity_results
        if item["match_score"] >= 75
    ]

    good_fit = [
        item
        for item in opportunity_results
        if 55 <= item["match_score"] < 75
    ]

    potential_fit = [
        item
        for item in opportunity_results
        if 35 <= item["match_score"] < 55
    ]

    needs_improvement = [
        item
        for item in opportunity_results
        if item["match_score"] < 35
    ]

    # ========================================================
    # SYNTHETIC MODEL DETECTION
    # ========================================================

    synthetic_predictions = sum(

        1

        for item in opportunity_results

        if item
        .get("ml", {})
        .get(
            "is_synthetic_demo",
            False
        )
    )

    synthetic_warning = (
        synthetic_predictions > 0
    )

    # ========================================================
    # RESPONSE
    # ========================================================

    return {

        "student_id":
            profile.id,

        # ====================================================
        # CAREER MISSION
        # ====================================================

        "career_mission": {

            "target_career":
                career_path["name"],

            "career_path_id":
                career_path["id"],

            "career_confidence":
                career_path["confidence"],

            "readiness_score":
                readiness,

            "readiness_label":
                _readiness_label(
                    readiness
                ),

            "mission_statement": (
                f"Become a competitive "
                f"{career_path['name']} "
                "by fixing your "
                "highest-impact skill "
                "gaps, building proof "
                "of ability, and "
                "targeting the right "
                "opportunities."
            ),
        },

        # ====================================================
        # STUDENT SNAPSHOT
        # ====================================================

        "student_snapshot": {

            "profile_completion":
                _safe_float(
                    getattr(
                        profile,
                        "profile_completion_percentage",
                        0
                    )
                ),

            "skill_count":
                len(student_skills),

            "verified_skill_count":
                sum(
                    1
                    for item
                    in student_skills
                    if item["verified"]
                ),

            "average_proficiency":
                round(

                    (
                        sum(
                            item[
                                "proficiency"
                            ]
                            for item
                            in student_skills
                        )
                        /
                        len(student_skills)
                    )

                    if student_skills
                    else 0,

                    2
                ),

            "assessment_average":
                assessment_average,

            "project_count":
                project_count,

            "active_opportunities":
                len(
                    opportunity_results
                ),

            "average_match_score":
                round(

                    (
                        sum(
                            item[
                                "match_score"
                            ]
                            for item
                            in opportunity_results
                        )
                        /
                        len(
                            opportunity_results
                        )
                    )

                    if opportunity_results
                    else 0,

                    1
                ),

            "average_skill_coverage":
                round(

                    (
                        sum(
                            item[
                                "skill_analysis"
                            ]["skill_coverage"]
                            for item
                            in opportunity_results
                        )
                        /
                        len(
                            opportunity_results
                        )
                    )

                    if opportunity_results
                    else 0,

                    1
                ),
        },

        # ====================================================
        # NEXT ACTION
        # ====================================================

        "next_best_action":
            next_best_action,

        # ====================================================
        # BOTTLENECKS
        # ====================================================

        "bottlenecks":
            bottlenecks,

        # ====================================================
        # ROADMAP
        # ====================================================

        "roadmap":
            roadmap,

        # ====================================================
        # OPPORTUNITY LANDSCAPE
        # ====================================================

        "opportunity_landscape": {

            "total":
                len(
                    opportunity_results
                ),

            "high_fit": {

                "count":
                    len(high_fit),

                "opportunities":
                    high_fit[:10],
            },

            "good_fit": {

                "count":
                    len(good_fit),

                "opportunities":
                    good_fit[:10],
            },

            "potential_fit": {

                "count":
                    len(potential_fit),

                "opportunities":
                    potential_fit[:10],
            },

            "needs_improvement": {

                "count":
                    len(
                        needs_improvement
                    ),

                "opportunities":
                    needs_improvement[:10],
            },

            "all_opportunities":
                opportunity_results,
        },

        # ====================================================
        # DATA QUALITY
        # ====================================================

        "data_quality": {

            "student_skills_available":
                len(student_skills),

            "assessment_data_available":
                assessment_average > 0,

            "projects_available":
                project_count > 0,

            "opportunities_available":
                len(opportunities),

            "prediction_errors":
                len(
                    prediction_errors
                ),
        },

        # ====================================================
        # AI ENGINE
        # ====================================================

        "ai_engine": {

            "student_facing":
                False,

            "capabilities": [

                "Opportunity matching",

                "Readiness estimation",

                "Outcome prediction",

                "Candidate similarity",

                "Explainable recommendations",

                "Student segmentation",

                "Adaptive roadmap generation",

            ],

            "models_used": [

                "Linear Regression",

                "Logistic Regression",

                "KNN",

                "Decision Tree",

                "Random Forest",

                "K-Means",

            ],
        },

        # ====================================================
        # ML STATUS
        # ====================================================

        "ml_status": {

            "mode_requested":
                mode,

            "synthetic_demo_predictions":
                synthetic_predictions,

            "synthetic_warning":
                synthetic_warning,

            "not_for_real_selection":
                synthetic_warning,

            "warning": (

                "Current predictions use "
                "synthetic demo training "
                "data and must not be used "
                "for real hiring or selection "
                "decisions."

                if synthetic_warning
                else None
            ),
        },

        # ====================================================
        # ERRORS
        # ====================================================

        "errors":
            prediction_errors,
    }