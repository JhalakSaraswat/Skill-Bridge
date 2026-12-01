from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

from app.models.assessment import (
    Assessment,
    AssessmentQuestion,
)

from app.services.gemini_question_generator import (
    generate_questions,
    generate_coding_questions,
)


# ==================================================
# ASSESSMENT BLUEPRINT
# ==================================================

@dataclass(frozen=True)
class AssessmentBlueprint:
    mode: str
    programming_language: Optional[str]
    mcq_count: int
    coding_count: int
    debugging_count: int


# ==================================================
# PROGRAMMING SKILLS
# ==================================================

PROGRAMMING_SKILLS = {
    "python": "Python",
    "java": "Java",
    "c++": "C++",
    "cpp": "C++",

    "javascript": "JavaScript",
    "java script": "JavaScript",
    "js": "JavaScript",

    "sql": "SQL",
    "mysql": "SQL",
    "postgresql": "SQL",

    "dbms": "SQL",
    "database": "SQL",
    "databases": "SQL",

    "data structures": "C++",
    "data structures and algorithms": "C++",
    "dsa": "C++",

    "pandas": "Python",
    "numpy": "Python",

    "machine learning": "Python",

    "fastapi": "Python",
    "flask": "Python",
    "django": "Python",

    "react": "JavaScript",

    "node.js": "JavaScript",
    "nodejs": "JavaScript",
}


# ==================================================
# GET SKILL NAME
# ==================================================

def get_skill_name(
    assessment: Assessment,
) -> str:

    if (
        assessment.skill
        and assessment.skill.name
    ):
        return assessment.skill.name.strip()

    if assessment.title:
        return assessment.title.strip()

    return "General"


# ==================================================
# DETECT PROGRAMMING LANGUAGE
# ==================================================

def detect_programming_language(
    skill_name: str,
) -> Optional[str]:

    normalized = (
        " ".join(
            skill_name.casefold().split()
        )
    )

    keywords = sorted(
        PROGRAMMING_SKILLS.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    )

    for keyword, language in keywords:

        if keyword in normalized:
            return language

    return None


# ==================================================
# GET ASSESSMENT BLUEPRINT
# ==================================================

def get_blueprint(
    assessment: Assessment,
) -> AssessmentBlueprint:

    skill_name = get_skill_name(
        assessment
    )

    language = detect_programming_language(
        skill_name
    )

    # Programming-oriented assessment
    #
    # 6 MCQ
    # 2 Coding
    # 2 Debugging
    #
    # TOTAL = 10
    if language:

        return AssessmentBlueprint(
            mode="mixed",
            programming_language=language,
            mcq_count=6,
            coding_count=2,
            debugging_count=2,
        )

    # Non-programming assessment
    #
    # 10 MCQ
    if not language:

        return AssessmentBlueprint(
            mode="mcq_only",
            programming_language=None,
            mcq_count=10,
            coding_count=0,
            debugging_count=0,
        )

    return AssessmentBlueprint(
        mode="mcq_only",
        programming_language=None,
        mcq_count=10,
        coding_count=0,
        debugging_count=0,
    )


# ==================================================
# GET ACTIVE QUESTIONS
# ==================================================

def _active_questions(
    db: Session,
    assessment_id: int,
    question_type: str,
    programming_language: Optional[str] = None,
) -> list[AssessmentQuestion]:

    query = (
        db.query(
            AssessmentQuestion
        )
        .filter(
            AssessmentQuestion.assessment_id
            == assessment_id,

            AssessmentQuestion.is_active.is_(
                True
            ),

            AssessmentQuestion.question_type
            == question_type,
        )
    )

    if programming_language:

        query = query.filter(
            AssessmentQuestion.programming_language
            == programming_language
        )

    return (
        query
        .order_by(
            AssessmentQuestion.id.asc()
        )
        .all()
    )


# ==================================================
# GET EXISTING QUESTION TEXT
# ==================================================

def _existing_texts(
    questions: list[AssessmentQuestion],
) -> list[str]:

    return [
        question.question_text.strip()
        for question in questions
        if question.question_text
    ]


# ==================================================
# NORMALIZE TEXT
# ==================================================

def _normalize_text(
    text: str,
) -> str:

    return " ".join(
        text.casefold().split()
    )


# ==================================================
# SAVE MCQs
# ==================================================

def _save_mcqs(
    db: Session,
    assessment: Assessment,
    required_total: int,
) -> int:

    existing = _active_questions(
        db=db,
        assessment_id=assessment.id,
        question_type="mcq",
    )

    current_count = len(existing)

    missing = max(
        0,
        required_total - current_count,
    )

    # Already enough MCQs
    if missing == 0:
        return 0

    existing_texts = _existing_texts(
        existing
    )

    normalized_existing = {
        _normalize_text(text)
        for text in existing_texts
    }

    # Generate ONLY missing questions
    generated = generate_questions(
        assessment_title=(
            assessment.title
        ),

        assessment_description=(
            assessment.description
            or ""
        ),

        skill_name=(
            get_skill_name(
                assessment
            )
        ),

        difficulty="intermediate",

        count=missing,

        existing_questions=(
            existing_texts
        ),
    )

    added = 0

    for item in generated:

        question_text = (
            item.question_text.strip()
        )

        question_key = _normalize_text(
            question_text
        )

        # Skip duplicate
        if question_key in normalized_existing:
            continue

        question = AssessmentQuestion(
            assessment_id=(
                assessment.id
            ),

            question_text=(
                question_text
            ),

            option_a=(
                item.option_a.strip()
            ),

            option_b=(
                item.option_b.strip()
            ),

            option_c=(
                item.option_c.strip()
            ),

            option_d=(
                item.option_d.strip()
            ),

            correct_option=(
                item.correct_option
            ),

            explanation=(
                item.explanation.strip()
            ),

            question_type="mcq",

            difficulty_level=(
                item.difficulty_level
                or "intermediate"
            ),

            topic=(
                item.topic.strip()
            ),

            subtopic=(
                item.subtopic.strip()
            ),

            marks=1,

            is_active=True,
        )

        db.add(question)

        normalized_existing.add(
            question_key
        )

        existing_texts.append(
            question_text
        )

        added += 1

    db.flush()

    return added


# ==================================================
# SAVE CODING / DEBUGGING QUESTIONS
# ==================================================

def _save_code_questions(
    db: Session,
    assessment: Assessment,
    language: str,
    question_type: str,
    required_total: int,
) -> int:

    existing = _active_questions(
        db=db,
        assessment_id=assessment.id,
        question_type=question_type,
        programming_language=language,
    )

    current_count = len(existing)

    missing = max(
        0,
        required_total - current_count,
    )

    # Already enough
    if missing == 0:
        return 0

    existing_texts = _existing_texts(
        existing
    )

    normalized_existing = {
        _normalize_text(text)
        for text in existing_texts
    }

    # IMPORTANT:
    # We request the TOTAL missing number at once.
    #
    # We do NOT require:
    # 1 basic + 1 intermediate
    #
    # This prevents the previous 0-coding problem.
    generated = generate_coding_questions(
        assessment_title=(
            assessment.title
        ),

        assessment_description=(
            assessment.description
            or ""
        ),

        skill_name=(
            get_skill_name(
                assessment
            )
        ),

        difficulty="intermediate",

        count=missing,

        programming_language=(
            language
        ),

        question_type=(
            question_type
        ),

        existing_questions=(
            existing_texts
        ),
    )

    added = 0

    for item in generated:

        question_text = (
            item.question_text.strip()
        )

        question_key = _normalize_text(
            question_text
        )

        # Skip duplicate instead of crashing
        if question_key in normalized_existing:
            continue

        question = AssessmentQuestion(
            assessment_id=(
                assessment.id
            ),

            question_text=(
                question_text
            ),

            option_a=None,
            option_b=None,
            option_c=None,
            option_d=None,

            correct_option=None,

            explanation=(
                item.explanation.strip()
            ),

            question_type=(
                question_type
            ),

            difficulty_level=(
                item.difficulty_level
                or "intermediate"
            ),

            topic=(
                item.topic.strip()
            ),

            subtopic=(
                item.subtopic.strip()
            ),

            marks=1,

            programming_language=(
                language
            ),

            starter_code=(
                item.starter_code
            ),

            sample_input=(
                item.sample_input
            ),

            sample_output=(
                item.sample_output
            ),

            test_cases=[
                case.model_dump()
                for case in item.test_cases
            ],

            is_active=True,
        )

        db.add(question)

        normalized_existing.add(
            question_key
        )

        existing_texts.append(
            question_text
        )

        added += 1

    db.flush()

    return added


# ==================================================
# VALIDATE QUESTION BANK
# ==================================================

def _validate_question_bank(
    db: Session,
    assessment: Assessment,
    blueprint: AssessmentBlueprint,
) -> None:

    # ==================================================
    # MCQ ONLY ASSESSMENT
    # ==================================================

    if blueprint.mode == "mcq_only":

        mcq_count = (
            db.query(
                AssessmentQuestion
            )
            .filter(
                AssessmentQuestion.assessment_id
                == assessment.id,

                AssessmentQuestion.is_active.is_(
                    True
                ),

                AssessmentQuestion.question_type
                == "mcq",
            )
            .count()
        )

        if mcq_count < blueprint.mcq_count:

            raise RuntimeError(
                f"Assessment '{assessment.title}' "
                f"has only {mcq_count}/"
                f"{blueprint.mcq_count} active MCQs "
                "after AI generation."
            )

        return

    # ==================================================
    # MIXED ASSESSMENT
    # ==================================================

    mcq_count = (
        db.query(
            AssessmentQuestion
        )
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,

            AssessmentQuestion.is_active.is_(
                True
            ),

            AssessmentQuestion.question_type
            == "mcq",
        )
        .count()
    )

    coding_count = (
        db.query(
            AssessmentQuestion
        )
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,

            AssessmentQuestion.is_active.is_(
                True
            ),

            AssessmentQuestion.question_type
            == "coding",

            AssessmentQuestion.programming_language
            == blueprint.programming_language,
        )
        .count()
    )

    debugging_count = (
        db.query(
            AssessmentQuestion
        )
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,

            AssessmentQuestion.is_active.is_(
                True
            ),

            AssessmentQuestion.question_type
            == "debugging",

            AssessmentQuestion.programming_language
            == blueprint.programming_language,
        )
        .count()
    )

    if mcq_count < blueprint.mcq_count:

        raise RuntimeError(
            f"Assessment '{assessment.title}' "
            f"has only {mcq_count}/"
            f"{blueprint.mcq_count} MCQs."
        )

    if coding_count < blueprint.coding_count:

        raise RuntimeError(
            f"Assessment '{assessment.title}' "
            f"has only {coding_count}/"
            f"{blueprint.coding_count} coding questions "
            f"for {blueprint.programming_language}."
        )

    if debugging_count < blueprint.debugging_count:

        raise RuntimeError(
            f"Assessment '{assessment.title}' "
            f"has only {debugging_count}/"
            f"{blueprint.debugging_count} debugging questions "
            f"for {blueprint.programming_language}."
        )


# ==================================================
# MAIN QUESTION BANK BUILDER
# ==================================================

def ensure_assessment_question_bank(
    db: Session,
    assessment: Assessment,
) -> AssessmentBlueprint:

    """
    Lazily prepares the assessment question bank.

    Programming-oriented skills:

        6 MCQ
        2 Coding
        2 Debugging

    Non-programming skills:

        10 MCQ

    Existing questions are reused.

    Only missing questions are generated by Gemini.
    """

    blueprint = get_blueprint(
        assessment
    )

    # ==================================================
    # NON-PROGRAMMING
    # ==================================================

    if blueprint.mode == "mcq_only":

        _save_mcqs(
            db=db,
            assessment=assessment,
            required_total=(
                blueprint.mcq_count
            ),
        )

    # ==================================================
    # PROGRAMMING
    # ==================================================

    else:

        # ------------------------------------------------
        # 6 MCQs
        # ------------------------------------------------

        _save_mcqs(
            db=db,
            assessment=assessment,
            required_total=6,
        )

        # ------------------------------------------------
        # 2 CODING QUESTIONS
        # ------------------------------------------------

        _save_code_questions(
            db=db,
            assessment=assessment,
            language=(
                blueprint.programming_language
            ),
            question_type="coding",
            required_total=2,
        )

        # ------------------------------------------------
        # 2 DEBUGGING QUESTIONS
        # ------------------------------------------------

        _save_code_questions(
            db=db,
            assessment=assessment,
            language=(
                blueprint.programming_language
            ),
            question_type="debugging",
            required_total=2,
        )

    # ==================================================
    # FINAL VALIDATION
    # ==================================================

    _validate_question_bank(
        db=db,
        assessment=assessment,
        blueprint=blueprint,
    )

    # ==================================================
    # COMMIT
    # ==================================================

    db.commit()

    return blueprint