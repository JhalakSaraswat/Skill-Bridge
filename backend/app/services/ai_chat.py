"""SkillBridge Career Assistant.

Database-driven career assistant.
No external AI API or API key is required.

The assistant uses the student's:
- Profile
- Skills and proficiency levels
- Skill gaps
- Recommendations
- Applications
- Available opportunities
- Match scores
"""


from typing import List, Dict

from sqlalchemy.orm import Session

from app.models.profile import StudentProfile
from app.models.skill import StudentSkill
from app.models.recommendation import Recommendation
from app.models.application import Application
from app.models.chat_message import ChatMessage
from app.models.opportunity import Opportunity

from app.services import matching


# ============================================================
# HELPERS
# ============================================================

def _get_student_skills(
    db: Session,
    profile: StudentProfile,
) -> List[StudentSkill]:

    return (
        db.query(StudentSkill)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )


def _get_skill_level(
    db: Session,
    profile: StudentProfile,
    skill_name: str,
) -> int:

    skills = _get_student_skills(db, profile)

    skill_name_lower = skill_name.strip().lower()

    for student_skill in skills:

        if not student_skill.skill:
            continue

        if student_skill.skill.name.strip().lower() == skill_name_lower:
            return int(student_skill.proficiency_level or 0)

    return 0


def _get_active_opportunities(
    db: Session,
) -> List[Opportunity]:

    return (
        db.query(Opportunity)
        .filter(Opportunity.status == "active")
        .all()
    )


# ============================================================
# STUDENT CONTEXT
# ============================================================

def _build_student_context(
    db: Session,
    profile: StudentProfile,
) -> Dict:

    skills = _get_student_skills(db, profile)

    skill_data = []

    for student_skill in skills:

        if not student_skill.skill:
            continue

        skill_data.append(
            {
                "name": student_skill.skill.name,
                "level": int(student_skill.proficiency_level or 0),
                "verified": bool(student_skill.is_verified),
            }
        )

    # --------------------------------------------------------
    # Recommendations
    # --------------------------------------------------------

    recommendations = (
        db.query(Recommendation)
        .filter(
            Recommendation.student_id == profile.id,
            Recommendation.is_completed == False,  # noqa: E712
        )
        .limit(10)
        .all()
    )

    recommendation_data = []

    for recommendation in recommendations:

        recommendation_data.append(
            {
                "title": recommendation.title,
                "priority": recommendation.priority,
            }
        )

    # --------------------------------------------------------
    # Applications
    # --------------------------------------------------------

    applications = (
        db.query(Application)
        .filter(Application.student_id == profile.id)
        .order_by(Application.applied_at.desc())
        .limit(10)
        .all()
    )

    application_data = []

    for application in applications:

        if not application.opportunity:
            continue

        application_data.append(
            {
                "title": application.opportunity.title,
                "status": application.status,
                "match_score": round(
                    float(application.match_score or 0)
                ),
            }
        )

    # --------------------------------------------------------
    # Opportunities + skill gaps
    # --------------------------------------------------------

    opportunities = _get_active_opportunities(db)

    gap_counter: Dict[str, int] = {}

    opportunity_matches = []

    for opportunity in opportunities:

        try:

            result = matching.compute_match(
                db,
                profile,
                opportunity,
            )

        except Exception:
            continue

        match_score = round(
            float(result.get("match_score", 0))
        )

        opportunity_matches.append(
            {
                "title": opportunity.title,
                "score": match_score,
                "missing": result.get(
                    "missing_skills",
                    [],
                ),
                "partial": result.get(
                    "partially_matched_skills",
                    [],
                ),
            }
        )

        for gap in result.get("missing_skills", []):

            skill_name = gap.get("skill_name")

            if skill_name:
                gap_counter[skill_name] = (
                    gap_counter.get(skill_name, 0) + 1
                )

        for gap in result.get(
            "partially_matched_skills",
            [],
        ):

            skill_name = gap.get("skill_name")

            if skill_name:
                gap_counter[skill_name] = (
                    gap_counter.get(skill_name, 0) + 1
                )

    top_gaps = sorted(
        gap_counter.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:10]

    # Highest matching opportunities

    opportunity_matches.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return {
        "name": (
            profile.user.full_name
            if profile.user
            else "Student"
        ),
        "preferred_role": profile.preferred_role,
        "department": profile.department,
        "college": profile.college_name,
        "cgpa": profile.cgpa,
        "skills": skill_data,
        "recommendations": recommendation_data,
        "applications": application_data,
        "top_gaps": top_gaps,
        "opportunities": opportunity_matches[:10],
    }


# ============================================================
# FORMAT SKILLS
# ============================================================

def _format_skills(context: Dict) -> str:

    skills = context["skills"]

    if not skills:
        return "You haven't added any skills yet."

    parts = []

    for skill in skills:

        verified = (
            ", verified"
            if skill["verified"]
            else ""
        )

        parts.append(
            f'{skill["name"]}: '
            f'level {skill["level"]}/5{verified}'
        )

    return ", ".join(parts)


# ============================================================
# FORMAT GAPS
# ============================================================

def _format_gaps(context: Dict) -> str:

    gaps = context["top_gaps"]

    if not gaps:
        return "No major skill gaps were detected."

    return ", ".join(
        f"{name} ({count} open roles)"
        for name, count in gaps
    )


# ============================================================
# FORMAT OPPORTUNITIES
# ============================================================

def _format_opportunities(context: Dict) -> str:

    opportunities = context["opportunities"]

    if not opportunities:
        return "There are no active opportunities available."

    lines = []

    for opportunity in opportunities[:5]:

        lines.append(
            f'{opportunity["title"]}: '
            f'{opportunity["score"]}% match'
        )

    return "\n".join(lines)


# ============================================================
# ANSWER: SKILLS
# ============================================================

def _answer_skills(context: Dict) -> str:

    skills_text = _format_skills(context)

    return (
        f"Here are your current SkillBridge skills:\n\n"
        f"{skills_text}\n\n"
        f"Your proficiency levels are measured from 0 to 5. "
        f"Verified skills are marked as verified."
    )


# ============================================================
# ANSWER: SKILL GAPS
# ============================================================

def _answer_gaps(context: Dict) -> str:

    gaps_text = _format_gaps(context)

    return (
        "Based on the active opportunities in SkillBridge, "
        "your main skill gaps are:\n\n"
        f"{gaps_text}\n\n"
        "Focus first on skills that appear in several "
        "opportunities because improving them can increase "
        "your eligibility for multiple roles."
    )


# ============================================================
# ANSWER: WHAT TO LEARN
# ============================================================

def _answer_learning(context: Dict) -> str:

    gaps = context["top_gaps"]

    if not gaps:

        return (
            "You don't currently have major gaps across the "
            "active opportunities. I'd recommend strengthening "
            "your existing skills through projects, assessments "
            "and practical experience."
        )

    top_skills = [
        name
        for name, _ in gaps[:5]
    ]

    numbered = "\n".join(
        f"{index}. {skill}"
        for index, skill in enumerate(
            top_skills,
            start=1,
        )
    )

    return (
        "Based on your current SkillBridge opportunities, "
        "I'd recommend learning these skills next:\n\n"
        f"{numbered}\n\n"
        "Start with the first 1–2 skills rather than trying "
        "to learn everything at once. After improving them, "
        "recheck your opportunity match scores."
    )


# ============================================================
# ANSWER: MATCH SCORE
# ============================================================

def _answer_match_score(
    context: Dict,
) -> str:

    opportunities = context["opportunities"]

    if not opportunities:

        return (
            "I don't have enough active opportunities to "
            "calculate a meaningful comparison right now."
        )

    best = opportunities[0]

    missing = best["missing"]
    partial = best["partial"]

    response = (
        f"Your strongest current match is "
        f"**{best['title']}** at "
        f"**{best['score']}%**."
    )

    if missing:

        missing_names = [
            item.get("skill_name")
            for item in missing
            if item.get("skill_name")
        ]

        if missing_names:

            response += (
                "\n\nMissing skills affecting the match: "
                + ", ".join(missing_names)
                + "."
            )

    if partial:

        partial_names = [
            item.get("skill_name")
            for item in partial
            if item.get("skill_name")
        ]

        if partial_names:

            response += (
                "\n\nSkills where you are partially "
                "meeting the requirement: "
                + ", ".join(partial_names)
                + "."
            )

    response += (
        "\n\nImproving the missing or partially matched "
        "skills should help increase your match score."
    )

    return response


# ============================================================
# ANSWER: BEST ROLE
# ============================================================

def _answer_best_role(context: Dict) -> str:

    opportunities = context["opportunities"]

    if not opportunities:

        return (
            "There are no active opportunities available "
            "to compare right now."
        )

    best = opportunities[0]

    response = (
        f"Based on your current SkillBridge data, "
        f"**{best['title']}** is your strongest match "
        f"at **{best['score']}%**."
    )

    if context["preferred_role"]:

        response += (
            f"\n\nYour preferred role is "
            f"**{context['preferred_role']}**, so this "
            "is also worth considering if it aligns with "
            "your career goal."
        )

    if len(opportunities) > 1:

        response += "\n\nOther strong matches:\n"

        for opportunity in opportunities[1:4]:

            response += (
                f'• {opportunity["title"]} — '
                f'{opportunity["score"]}% match\n'
            )

    return response


# ============================================================
# ANSWER: APPLICATIONS
# ============================================================

def _answer_applications(context: Dict) -> str:

    applications = context["applications"]

    if not applications:

        return (
            "You haven't submitted any applications yet. "
            "Check the Opportunities section to find roles "
            "that match your skills."
        )

    lines = []

    for application in applications:

        lines.append(
            f'• {application["title"]} — '
            f'{application["status"]} — '
            f'{application["match_score"]}% match'
        )

    return (
        "Here are your recent applications:\n\n"
        + "\n".join(lines)
    )


# ============================================================
# ANSWER: PROFILE
# ============================================================

def _answer_profile(context: Dict) -> str:

    name = context["name"]

    skills_count = len(context["skills"])

    cgpa = context["cgpa"]

    role = (
        context["preferred_role"]
        or "not set"
    )

    return (
        f"Here's a quick summary of your SkillBridge profile, "
        f"{name}:\n\n"
        f"• Preferred role: {role}\n"
        f"• Skills added: {skills_count}\n"
        f"• CGPA: {cgpa if cgpa is not None else 'Not set'}\n"
        f"• Main skill gaps: {_format_gaps(context)}\n\n"
        "Adding more relevant skills, projects and completing "
        "assessments can strengthen your profile."
    )


# ============================================================
# MAIN RESPONSE ENGINE
# ============================================================

def get_ai_reply(
    db: Session,
    profile: StudentProfile,
    history: List[ChatMessage],
    user_message: str,
) -> str:

    context = _build_student_context(
        db,
        profile,
    )

    message = user_message.strip().lower()

    if not message:

        return (
            "Ask me something about your skills, "
            "skill gaps, match scores, opportunities "
            "or career path."
        )

    # --------------------------------------------------------
    # SKILLS
    # --------------------------------------------------------

    if (
        "my skills" in message
        or "my skill" in message
        or "what skills" in message
        or "skills do i have" in message
    ):

        return _answer_skills(context)

    # --------------------------------------------------------
    # SKILL GAPS
    # --------------------------------------------------------

    if (
        "skill gap" in message
        or "skill gaps" in message
        or "missing skill" in message
        or "missing skills" in message
        or "weak skills" in message
    ):

        return _answer_gaps(context)

    # --------------------------------------------------------
    # LEARNING
    # --------------------------------------------------------

    if (
        "what should i learn" in message
        or "what should i study" in message
        or "learn next" in message
        or "study next" in message
        or "what to learn" in message
    ):

        return _answer_learning(context)

    # --------------------------------------------------------
    # MATCH SCORE
    # --------------------------------------------------------

    if (
        "match score" in message
        or "match" in message
        or "score low" in message
        or "score" in message
        or "why is my match" in message
    ):

        return _answer_match_score(context)

    # --------------------------------------------------------
    # BEST ROLE
    # --------------------------------------------------------

    if (
        "which role" in message
        or "best role" in message
        or "best job" in message
        or "which job" in message
        or "career path" in message
    ):

        return _answer_best_role(context)

    # --------------------------------------------------------
    # APPLICATIONS
    # --------------------------------------------------------

    if (
        "my applications" in message
        or "applications" in message
        or "applied" in message
    ):

        return _answer_applications(context)

    # --------------------------------------------------------
    # PROFILE
    # --------------------------------------------------------

    if (
        "my profile" in message
        or "profile" in message
        or "profile strong" in message
        or "improve my profile" in message
    ):

        return _answer_profile(context)

    # --------------------------------------------------------
    # GREETING
    # --------------------------------------------------------

    if message in {
        "hi",
        "hello",
        "hey",
        "hii",
        "good morning",
        "good afternoon",
        "good evening",
    }:

        return (
            f"Hi {context['name']}! 👋\n\n"
            "I'm your SkillBridge Career Assistant. "
            "You can ask me about your skills, skill gaps, "
            "match scores, opportunities, applications, "
            "or what you should learn next."
        )

    # --------------------------------------------------------
    # FALLBACK
    # --------------------------------------------------------

    return (
        "I can help you with your SkillBridge career journey. "
        "Try asking:\n\n"
        "• What are my skill gaps?\n"
        "• Why is my match score low?\n"
        "• What should I learn next?\n"
        "• Which role fits me best?\n"
        "• What are my current skills?\n"
        "• Show my applications."
    )