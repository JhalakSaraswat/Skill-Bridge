from collections import Counter
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.assessment import Assessment, AssessmentQuestion

from app.services.gemini_question_generator import (
    generate_questions,
    generate_coding_questions,
)


router = APIRouter(
    prefix="/api/v1/admin/ai-assessments",
    tags=["AI Assessment Generator"],
)


DIFFICULTIES = [
    "basic",
    "intermediate",
    "advanced",
]


QUESTIONS_PER_DIFFICULTY = 5


# ============================================================
# 1. RESPONSE SCHEMAS
# ============================================================


class GenerationResult(BaseModel):
    assessment_id: int
    assessment_title: str
    questions_added: int
    difficulty_counts: dict[str, int]


class GenerateAllResult(BaseModel):
    assessments_processed: int
    total_questions_added: int
    results: list[GenerationResult]


class CodeGenerationRequest(BaseModel):
    difficulty: Literal[
        "basic",
        "intermediate",
        "advanced",
    ]

    programming_language: Literal[
        "Python",
        "C++",
        "Java",
        "JavaScript",
    ]

    count: int = Field(
        default=5,
        ge=1,
        le=20,
    )


class CompleteAssessmentResult(BaseModel):
    assessment_id: int
    assessment_title: str
    skill_name: str
    programming_assessment: bool

    mcq_added: int
    coding_added: int
    debugging_added: int

    total_questions_added: int

    final_question_counts: dict[str, int]


class CodeGenerationResult(BaseModel):
    assessment_id: int
    assessment_title: str
    question_type: str
    programming_language: str
    difficulty: str
    questions_added: int


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================


def get_active_mcqs(
    db: Session,
    assessment_id: int,
):
    """
    Return all active MCQ questions for an assessment.
    """

    return (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id
            == assessment_id,

            AssessmentQuestion.is_active.is_(True),

            AssessmentQuestion.question_type
            == "mcq",
        )
        .order_by(
            AssessmentQuestion.id.asc()
        )
        .all()
    )


def get_active_code_questions(
    db: Session,
    assessment_id: int,
    question_type: str,
    programming_language: str,
    difficulty: str,
):
    """
    Return active coding/debugging questions
    matching the requested language and difficulty.
    """

    return (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id
            == assessment_id,

            AssessmentQuestion.is_active.is_(True),

            AssessmentQuestion.question_type
            == question_type,

            AssessmentQuestion.programming_language
            == programming_language,

            AssessmentQuestion.difficulty_level
            == difficulty,
        )
        .order_by(
            AssessmentQuestion.id.asc()
        )
        .all()
    )


def normalize_question(
    text: str,
) -> str:
    """
    Normalize question text for duplicate detection.
    """

    return " ".join(
        text.casefold().split()
    )


def get_active_assessment(
    db: Session,
    assessment_id: int,
):
    """
    Fetch an active assessment.
    """

    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id
            == assessment_id,

            Assessment.is_active.is_(True),
        )
        .first()
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Active assessment not found.",
        )

    return assessment


def get_assessment_skill_name(
    assessment: Assessment,
) -> str:
    """
    Safely determine the skill name used
    by the AI question generator.
    """

    if (
        assessment.skill
        and assessment.skill.name
    ):
        return (
            assessment.skill.name.strip()
        )

    return (
        assessment.title.strip()
    )


# ============================================================
# 3. EXISTING MCQ GENERATION
# ============================================================


def generate_for_assessment(
    db: Session,
    assessment: Assessment,
) -> GenerationResult:

    existing_questions = get_active_mcqs(
        db,
        assessment.id,
    )

    existing_texts = [
        question.question_text.strip()
        for question in existing_questions
        if question.question_text
    ]

    counts = Counter(
        (
            question.difficulty_level
            or ""
        ).strip().lower()
        for question in existing_questions
    )

    total_added = 0

    skill_name = get_assessment_skill_name(
        assessment
    )

    for difficulty in DIFFICULTIES:

        current_count = counts.get(
            difficulty,
            0,
        )

        missing_count = max(
            0,
            QUESTIONS_PER_DIFFICULTY
            - current_count,
        )

        if missing_count == 0:
            continue

        try:

            generated = generate_questions(
                assessment_title=(
                    assessment.title
                ),

                assessment_description=(
                    assessment.description
                    or ""
                ),

                skill_name=skill_name,

                difficulty=difficulty,

                count=missing_count,

                existing_questions=(
                    existing_texts
                ),
            )

        except Exception as error:

            raise RuntimeError(
                f"MCQ generation failed for "
                f"{assessment.title} "
                f"({difficulty}): {error}"
            ) from error

        existing_normalized = {
            normalize_question(text)
            for text in existing_texts
        }

        new_records = []

        for item in generated:

            question_text = (
                item.question_text.strip()
            )

            normalized = (
                normalize_question(
                    question_text
                )
            )

            if normalized in existing_normalized:
                continue

            record = AssessmentQuestion(
                assessment_id=assessment.id,

                question_text=question_text,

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

                difficulty_level=difficulty,

                topic=item.topic.strip(),

                subtopic=(
                    item.subtopic.strip()
                ),

                marks=1,

                is_active=True,
            )

            new_records.append(record)

            existing_normalized.add(
                normalized
            )

            existing_texts.append(
                question_text
            )

        if (
            len(new_records)
            != missing_count
        ):
            raise RuntimeError(
                f"Gemini generated duplicate "
                f"MCQs for {assessment.title} "
                f"({difficulty}). "

                f"Expected {missing_count} "
                f"new questions but got "
                f"{len(new_records)} after "
                f"duplicate checking."
            )

        db.add_all(
            new_records
        )

        db.flush()

        total_added += (
            len(new_records)
        )

        counts[difficulty] += (
            len(new_records)
        )

    return GenerationResult(
        assessment_id=assessment.id,

        assessment_title=(
            assessment.title
        ),

        questions_added=total_added,

        difficulty_counts={
            difficulty: counts.get(
                difficulty,
                0,
            )
            for difficulty
            in DIFFICULTIES
        },
    )


# ============================================================
# 4. CODING / DEBUGGING GENERATION
# ============================================================


def generate_code_questions_for_assessment(
    db: Session,
    assessment: Assessment,
    request: CodeGenerationRequest,
    question_type: Literal[
        "coding",
        "debugging",
    ],
) -> CodeGenerationResult:

    skill_name = get_assessment_skill_name(
        assessment
    )

    # --------------------------------------------------------
    # Generator language mapping
    # --------------------------------------------------------

    language_mapping = {
        "Python": "Python",
        "C++": "cpp",
        "Java": "Java",
        "JavaScript": "JavaScript",
    }

    generator_language = (
        language_mapping[
            request.programming_language
        ]
    )

    database_language = (
        request.programming_language
    )

    # --------------------------------------------------------
    # Existing questions
    # --------------------------------------------------------

    existing_questions = (
        get_active_code_questions(
            db=db,
            assessment_id=assessment.id,
            question_type=question_type,
            programming_language=(
                database_language
            ),
            difficulty=request.difficulty,
        )
    )

    existing_texts = [
        question.question_text.strip()
        for question
        in existing_questions
        if question.question_text
    ]

    # --------------------------------------------------------
    # Generate using Gemini
    # --------------------------------------------------------

    try:

        generated = generate_coding_questions(
            assessment_title=(
                assessment.title
            ),

            assessment_description=(
                assessment.description
                or ""
            ),

            skill_name=skill_name,

            difficulty=(
                request.difficulty
            ),

            count=request.count,

            programming_language=(
                generator_language
            ),

            question_type=(
                question_type
            ),

            existing_questions=(
                existing_texts
            ),
        )

    except Exception as error:

        raise RuntimeError(
            f"{question_type.title()} "
            f"generation failed for "
            f"{assessment.title}: {error}"
        ) from error

    # --------------------------------------------------------
    # Duplicate protection
    # --------------------------------------------------------

    existing_normalized = {
        normalize_question(text)
        for text in existing_texts
    }

    new_records = []

    for item in generated:

        question_text = (
            item.question_text.strip()
        )

        normalized = (
            normalize_question(
                question_text
            )
        )

        if (
            normalized
            in existing_normalized
        ):
            continue

        # ----------------------------------------------------
        # Hidden test cases are stored in DB.
        #
        # Student-facing endpoints must not
        # expose these test cases.
        # ----------------------------------------------------

        hidden_test_cases = [
            test_case.model_dump()
            for test_case
            in item.test_cases
        ]

        record = AssessmentQuestion(
            assessment_id=assessment.id,

            question_text=question_text,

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
                request.difficulty
            ),

            topic=item.topic.strip(),

            subtopic=(
                item.subtopic.strip()
            ),

            programming_language=(
                database_language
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

            test_cases=(
                hidden_test_cases
            ),

            marks=1,

            is_active=True,
        )

        new_records.append(
            record
        )

        existing_normalized.add(
            normalized
        )

    # --------------------------------------------------------
    # We require exactly the requested number
    # --------------------------------------------------------

    if (
        len(new_records)
        != request.count
    ):

        raise RuntimeError(
            f"Gemini generated duplicate "
            f"{question_type} questions. "

            f"Expected {request.count} "
            f"new questions but got "
            f"{len(new_records)} after "
            f"duplicate checking. "

            "No questions were committed."
        )

    db.add_all(
        new_records
    )

    db.flush()

    return CodeGenerationResult(
        assessment_id=assessment.id,

        assessment_title=(
            assessment.title
        ),

        question_type=question_type,

        programming_language=(
            database_language
        ),

        difficulty=(
            request.difficulty
        ),

        questions_added=(
            len(new_records)
        ),
    )


# ============================================================
# 5. EXISTING MCQ GENERATION ENDPOINT
# ============================================================


@router.post(
    "/{assessment_id}/generate",
    response_model=GenerationResult,
)
def generate_assessment_questions(
    assessment_id: int,

    db: Session = Depends(
        get_db
    ),

    admin=Depends(
        require_admin
    ),
):

    assessment = get_active_assessment(
        db,
        assessment_id,
    )

    try:

        result = generate_for_assessment(
            db,
            assessment,
        )

        db.commit()

        return result

    except Exception as error:

        db.rollback()

        if isinstance(
            error,
            HTTPException,
        ):
            raise error

        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


# ============================================================
# 6. COMPLETE ASSESSMENT GENERATION
# ============================================================


PROGRAMMING_SKILLS = {
    "python",
    "java",
    "c++",
    "javascript",

    "data structures and algorithms",
    "data structures & algorithms",
    "dsa",
}


def is_programming_assessment(
    assessment: Assessment,
) -> bool:

    skill_name = (
        assessment.skill.name
        if assessment.skill
        else assessment.title
    )

    normalized = " ".join(
        skill_name.strip()
        .casefold()
        .split()
    )

    return (
        normalized
        in PROGRAMMING_SKILLS
    )


def get_question_counts(
    db: Session,
    assessment_id: int,
) -> dict[str, int]:

    questions = (
        db.query(
            AssessmentQuestion
        )
        .filter(
            AssessmentQuestion.assessment_id
            == assessment_id,

            AssessmentQuestion.is_active.is_(True),
        )
        .all()
    )

    counts = Counter(
        (
            question.question_type
            or "mcq"
        )
        .strip()
        .lower()
        for question in questions
    )

    return {
        "mcq": counts.get(
            "mcq",
            0,
        ),

        "coding": counts.get(
            "coding",
            0,
        ),

        "debugging": counts.get(
            "debugging",
            0,
        ),
    }


def generate_required_mcqs(
    db: Session,
    assessment: Assessment,
    target_count: int = 6,
) -> int:

    existing_questions = (
        get_active_mcqs(
            db,
            assessment.id,
        )
    )

    missing_count = max(
        0,
        target_count
        - len(existing_questions),
    )

    if missing_count == 0:
        return 0

    skill_name = (
        get_assessment_skill_name(
            assessment
        )
    )

    existing_texts = [
        question.question_text.strip()
        for question
        in existing_questions
        if question.question_text
    ]

    # --------------------------------------------------------
    # Six-question blueprint:
    #
    # 2 Basic
    # 2 Intermediate
    # 2 Advanced
    #
    # If some questions already exist,
    # only the missing number is generated.
    # --------------------------------------------------------

    difficulty_plan = []

    for difficulty in DIFFICULTIES:
        difficulty_plan.extend(
            [difficulty, difficulty]
        )

    difficulty_plan = (
        difficulty_plan[
            :missing_count
        ]
    )

    added = 0

    for difficulty in difficulty_plan:

        generated = generate_questions(
            assessment_title=(
                assessment.title
            ),

            assessment_description=(
                assessment.description
                or ""
            ),

            skill_name=skill_name,

            difficulty=difficulty,

            count=1,

            existing_questions=(
                existing_texts
            ),
        )

        existing_normalized = {
            normalize_question(text)
            for text in existing_texts
        }

        for item in generated:

            question_text = (
                item.question_text.strip()
            )

            normalized = (
                normalize_question(
                    question_text
                )
            )

            if (
                normalized
                in existing_normalized
            ):
                raise RuntimeError(
                    f"Gemini generated a "
                    f"duplicate MCQ for "
                    f"{assessment.title}."
                )

            record = AssessmentQuestion(
                assessment_id=assessment.id,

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

                difficulty_level=difficulty,

                topic=item.topic.strip(),

                subtopic=(
                    item.subtopic.strip()
                ),

                marks=1,

                is_active=True,
            )

            db.add(record)

            db.flush()

            existing_texts.append(
                question_text
            )

            added += 1

    return added


@router.post(
    "/{assessment_id}/generate-complete",
    response_model=CompleteAssessmentResult,
)
def generate_complete_assessment(
    assessment_id: int,

    db: Session = Depends(
        get_db
    ),

    admin=Depends(
        require_admin
    ),
):

    """
    Generate the complete SkillBridge
    assessment blueprint.

    Programming skills:

        6 MCQ
        2 Coding
        2 Debugging

    Non-programming skills:

        6 MCQ

    Existing active questions are preserved.

    Only missing questions are generated.
    """

    assessment = (
        get_active_assessment(
            db,
            assessment_id,
        )
    )

    programming = (
        is_programming_assessment(
            assessment
        )
    )

    try:

        # ====================================================
        # STEP 1 — Generate MCQs
        # ====================================================

        mcq_added = (
            generate_required_mcqs(
                db=db,
                assessment=assessment,
                target_count=6,
            )
        )

        coding_added = 0
        debugging_added = 0

        # ====================================================
        # STEP 2 — Programming questions
        # ====================================================

        if programming:

            skill_name = (
                get_assessment_skill_name(
                    assessment
                )
            )

            normalized_skill = (
                " ".join(
                    skill_name
                    .strip()
                    .casefold()
                    .split()
                )
            )

            language_map = {
                "python": "Python",
                "java": "Java",
                "c++": "C++",
                "javascript": "JavaScript",

                "data structures and algorithms":
                    "C++",

                "data structures & algorithms":
                    "C++",

                "dsa":
                    "C++",
            }

            programming_language = (
                language_map.get(
                    normalized_skill,
                    "Python",
                )
            )

            # ------------------------------------------------
            # Current question counts
            # ------------------------------------------------

            existing_counts = (
                get_question_counts(
                    db,
                    assessment.id,
                )
            )

            # ------------------------------------------------
            # Coding questions
            # ------------------------------------------------

            coding_missing = max(
                0,
                2
                - existing_counts[
                    "coding"
                ],
            )

            if coding_missing:

                coding_result = (
                    generate_code_questions_for_assessment(
                        db=db,

                        assessment=assessment,

                        request=(
                            CodeGenerationRequest(
                                difficulty=(
                                    "intermediate"
                                ),

                                programming_language=(
                                    programming_language
                                ),

                                count=(
                                    coding_missing
                                ),
                            )
                        ),

                        question_type="coding",
                    )
                )

                coding_added = (
                    coding_result
                    .questions_added
                )

            # ------------------------------------------------
            # Debugging questions
            # ------------------------------------------------

            debugging_missing = max(
                0,
                2
                - existing_counts[
                    "debugging"
                ],
            )

            if debugging_missing:

                debugging_result = (
                    generate_code_questions_for_assessment(
                        db=db,

                        assessment=assessment,

                        request=(
                            CodeGenerationRequest(
                                difficulty=(
                                    "intermediate"
                                ),

                                programming_language=(
                                    programming_language
                                ),

                                count=(
                                    debugging_missing
                                ),
                            )
                        ),

                        question_type=(
                            "debugging"
                        ),
                    )
                )

                debugging_added = (
                    debugging_result
                    .questions_added
                )

        # ====================================================
        # STEP 3 — Verify final blueprint
        # ====================================================

        final_counts = (
            get_question_counts(
                db,
                assessment.id,
            )
        )

        required_counts = {
            "mcq": 6,

            "coding": (
                2
                if programming
                else 0
            ),

            "debugging": (
                2
                if programming
                else 0
            ),
        }

        for (
            question_type,
            required,
        ) in required_counts.items():

            if (
                final_counts.get(
                    question_type,
                    0,
                )
                < required
            ):

                raise RuntimeError(
                    f"Assessment is still "
                    f"incomplete. "

                    f"Required {required} "
                    f"{question_type} "
                    f"questions, but only "

                    f"{final_counts.get(question_type, 0)} "
                    f"are available."
                )

        # ====================================================
        # STEP 4 — Commit
        # ====================================================

        db.commit()

        return CompleteAssessmentResult(
            assessment_id=(
                assessment.id
            ),

            assessment_title=(
                assessment.title
            ),

            skill_name=(
                get_assessment_skill_name(
                    assessment
                )
            ),

            programming_assessment=(
                programming
            ),

            mcq_added=(
                mcq_added
            ),

            coding_added=(
                coding_added
            ),

            debugging_added=(
                debugging_added
            ),

            total_questions_added=(
                mcq_added
                + coding_added
                + debugging_added
            ),

            final_question_counts=(
                final_counts
            ),
        )

    except Exception as error:

        db.rollback()

        if isinstance(
            error,
            HTTPException,
        ):
            raise error

        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


# ============================================================
# 7. GENERATE ALL MCQ QUESTIONS
# ============================================================


@router.post(
    "/generate-all",
    response_model=GenerateAllResult,
)
def generate_all_assessment_questions(
    db: Session = Depends(
        get_db
    ),

    admin=Depends(
        require_admin
    ),
):

    assessments = (
        db.query(Assessment)
        .filter(
            Assessment.is_active.is_(True)
        )
        .order_by(
            Assessment.id.asc()
        )
        .all()
    )

    if not assessments:

        raise HTTPException(
            status_code=404,
            detail=(
                "No active assessments found."
            ),
        )

    results = []

    total_added = 0

    try:

        for assessment in assessments:

            result = (
                generate_for_assessment(
                    db,
                    assessment,
                )
            )

            results.append(
                result
            )

            total_added += (
                result.questions_added
            )

        db.commit()

        return GenerateAllResult(
            assessments_processed=(
                len(results)
            ),

            total_questions_added=(
                total_added
            ),

            results=results,
        )

    except Exception as error:

        db.rollback()

        if isinstance(
            error,
            HTTPException,
        ):
            raise error

        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


# ============================================================
# 8. GENERATE CODING QUESTIONS
# ============================================================


@router.post(
    "/{assessment_id}/generate-coding",
    response_model=CodeGenerationResult,
)
def generate_coding_assessment_questions(
    assessment_id: int,

    request: CodeGenerationRequest,

    db: Session = Depends(
        get_db
    ),

    admin=Depends(
        require_admin
    ),
):

    assessment = (
        get_active_assessment(
            db,
            assessment_id,
        )
    )

    try:

        result = (
            generate_code_questions_for_assessment(
                db=db,

                assessment=assessment,

                request=request,

                question_type="coding",
            )
        )

        db.commit()

        return result

    except Exception as error:

        db.rollback()

        if isinstance(
            error,
            HTTPException,
        ):
            raise error

        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


# ============================================================
# 9. GENERATE DEBUGGING QUESTIONS
# ============================================================


@router.post(
    "/{assessment_id}/generate-debugging",
    response_model=CodeGenerationResult,
)
def generate_debugging_assessment_questions(
    assessment_id: int,

    request: CodeGenerationRequest,

    db: Session = Depends(
        get_db
    ),

    admin=Depends(
        require_admin
    ),
):

    assessment = (
        get_active_assessment(
            db,
            assessment_id,
        )
    )

    try:

        result = (
            generate_code_questions_for_assessment(
                db=db,

                assessment=assessment,

                request=request,

                question_type="debugging",
            )
        )

        db.commit()

        return result

    except Exception as error:

        db.rollback()

        if isinstance(
            error,
            HTTPException,
        ):
            raise error

        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error