from datetime import datetime, timezone
from typing import List
import random

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student, require_admin

from app.models.user import User
from app.models.profile import StudentProfile
from app.models.skill import Skill, StudentSkill

from app.models.assessment import (
    Assessment,
    AssessmentQuestion,
    AssessmentAttempt,
    AssessmentAnswer,
    AssessmentAttemptQuestion,
)

from app.schemas.assessment import (
    AssessmentResponse,
    AssessmentDetailResponse,
    StartAttemptResponse,
    SubmitAttemptRequest,
    AttemptResultResponse,
    AttemptHistoryResponse,
    AssessmentCreateAdmin,
    QuestionForAttempt,
    AdaptiveQuestionResponse,
    AdaptiveAnswerRequest,
    AdaptiveAnswerResponse,
)

from app.services import recommendations

from app.services.code_execution_service import (
    evaluate_code,
    CodeExecutionError,
)

from app.services.assessment_engine import (
    get_starting_difficulty,
    select_questions,
    get_seen_question_ids,
    create_attempt_question_records,
    get_attempt_questions,
    adjust_difficulty,
    select_next_question,
    create_attempt_question_record,
    MAX_QUESTIONS_PER_ATTEMPT,
    DIFFICULTY_LEVELS,
)


router = APIRouter(tags=["Assessments"])


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def _proficiency_from_score(score: float) -> int:
    if score >= 90:
        return 5
    if score >= 75:
        return 4
    if score >= 60:
        return 3
    if score >= 40:
        return 2
    return 1


def _get_student_profile(db: Session, user_id: int):
    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == user_id)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=400,
            detail="Student profile not found.",
        )

    return profile


def _get_owned_attempt(
    db: Session,
    attempt_id: int,
    profile_id: int,
):
    attempt = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.id == attempt_id)
        .first()
    )

    if not attempt:
        raise HTTPException(
            status_code=404,
            detail="Attempt not found.",
        )

    if attempt.student_id != profile_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own attempts.",
        )

    return attempt


def _get_question_response(
    question: AssessmentQuestion,
    option_order=None,
):
    """
    Return student-safe question data.

    Never expose correct answers or hidden test cases.
    """

    data = {
        "id": question.id,
        "question_text": question.question_text,
        "question_type": question.question_type,
        "difficulty_level": question.difficulty_level,
        "topic": question.topic,
        "subtopic": question.subtopic,
        "marks": question.marks,
        "programming_language": question.programming_language,
        "starter_code": question.starter_code,
        "sample_input": question.sample_input,
        "sample_output": question.sample_output,
    }

    if question.question_type == "mcq":
        original_options = {
            "A": question.option_a,
            "B": question.option_b,
            "C": question.option_c,
            "D": question.option_d,
        }

        order = option_order or ["A", "B", "C", "D"]

        data.update({
            "option_a": original_options[order[0]],
            "option_b": original_options[order[1]],
            "option_c": original_options[order[2]],
            "option_d": original_options[order[3]],
        })

    return QuestionForAttempt(**data)


def _get_saved_attempt_response(
    db: Session,
    attempt: AssessmentAttempt,
):
    records = get_attempt_questions(db, attempt.id)

    if not records:
        raise HTTPException(
            status_code=409,
            detail="No saved questions exist for this attempt.",
        )

    questions = []

    for record in records:
        question = record.question

        if not question or not question.is_active:
            raise HTTPException(
                status_code=409,
                detail="An assigned question is no longer available.",
            )

        questions.append(
            _get_question_response(
                question,
                record.option_order,
            )
        )

    return StartAttemptResponse(
        attempt_id=attempt.id,
        assessment_id=attempt.assessment_id,
        questions=questions,
        started_at=attempt.started_at,
        current_difficulty=attempt.current_difficulty or "basic",
    )


def _update_student_skill(
    db: Session,
    attempt: AssessmentAttempt,
    profile: StudentProfile,
    score_pct: float,
):
    skill_id = attempt.assessment.skill_id

    previous_scores = (
        db.query(AssessmentAttempt.score_percentage)
        .filter(
            AssessmentAttempt.student_id == profile.id,
            AssessmentAttempt.assessment_id == attempt.assessment_id,
            AssessmentAttempt.status == "submitted",
        )
        .all()
    )

    scores = [
        row[0]
        for row in previous_scores
        if row[0] is not None
    ]

    highest = max(scores + [score_pct])

    student_skill = (
        db.query(StudentSkill)
        .filter(
            StudentSkill.student_id == profile.id,
            StudentSkill.skill_id == skill_id,
        )
        .first()
    )

    suggested_level = _proficiency_from_score(highest)
    is_verified = highest >= 60

    if student_skill:
        student_skill.assessment_score = int(highest)
        student_skill.is_verified = is_verified

        if suggested_level > student_skill.proficiency_level:
            student_skill.proficiency_level = suggested_level
            student_skill.source = "assessment"

    else:
        student_skill = StudentSkill(
            student_id=profile.id,
            skill_id=skill_id,
            proficiency_level=suggested_level,
            source="assessment",
            assessment_score=int(highest),
            is_verified=is_verified,
        )

        db.add(student_skill)


# ==================================================
# QUESTION SELECTION
# ==================================================

def _select_mixed_questions(
    db: Session,
    assessment: Assessment,
    student_id: int,
    question_count: int = None,
    starting_difficulty: str = "basic",
) -> list:
    """
    Select the correct assessment blueprint based on the skill.

    Programming-oriented skills:
        6 MCQs + 2 coding + 2 debugging = 10 questions

    Non-programming / knowledge-oriented skills:
        6 MCQs = 6 questions

    This prevents skills such as Machine Learning, Power BI, React,
    SQL, DBMS, Statistics, Git, Linux, etc. from incorrectly requiring
    executable coding/debugging questions.
    """

    skill_name = ""

    if assessment.skill:
        skill_name = (
            assessment.skill.name or ""
        ).strip().lower()

    # --------------------------------------------------
    # SKILLS THAT REQUIRE EXECUTABLE CODING QUESTIONS
    # --------------------------------------------------

    programming_skills = {
        "python",
        "java",
        "c++",
        "javascript",
        "data structures and algorithms",
        "data structures & algorithms",
        "dsa",
    }

    requires_coding = skill_name in programming_skills

    # --------------------------------------------------
    # ASSESSMENT BLUEPRINT
    # --------------------------------------------------

    if requires_coding:

        required_counts = {
            "mcq": 6,
            "coding": 2,
            "debugging": 2,
        }

        expected_total = 10

    else:

        required_counts = {
            "mcq": 6,
        }

        expected_total = 6

    # --------------------------------------------------
    # FETCH ACTIVE QUESTIONS
    # --------------------------------------------------

    all_questions = (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id == assessment.id,
            AssessmentQuestion.is_active.is_(True),
            AssessmentQuestion.question_type.in_(
                list(required_counts.keys())
            ),
            AssessmentQuestion.difficulty_level.in_(
                DIFFICULTY_LEVELS
            ),
        )
        .all()
    )

    # --------------------------------------------------
    # NO QUESTIONS
    # --------------------------------------------------

    if not all_questions:
        raise ValueError(
            f"No active questions are available for "
            f"{assessment.skill.name if assessment.skill else 'this assessment'}."
        )

    # --------------------------------------------------
    # GET QUESTIONS ALREADY SEEN BY STUDENT
    # --------------------------------------------------

    seen_ids = get_seen_question_ids(
        db,
        assessment.id,
        student_id,
    )

    selected = []

    # --------------------------------------------------
    # SELECT EACH REQUIRED QUESTION TYPE
    # --------------------------------------------------

    for question_type, required in required_counts.items():

        type_questions = [
            q
            for q in all_questions
            if (
                q.question_type or "mcq"
            ).lower() == question_type
        ]

        # --------------------------------------------------
        # CHECK REQUIRED COUNT
        # --------------------------------------------------

        if len(type_questions) < required:

            raise ValueError(
                f"{assessment.skill.name if assessment.skill else 'This assessment'} "
                f"requires {required} active "
                f"{question_type} questions, "
                f"but only {len(type_questions)} are available. "
                f"Generate the missing {question_type} questions first."
            )

        # --------------------------------------------------
        # PREFER UNSEEN QUESTIONS
        # --------------------------------------------------

        unseen = [
            q
            for q in type_questions
            if q.id not in seen_ids
        ]

        if len(unseen) >= required:
            pool = unseen
        else:
            pool = type_questions

        # --------------------------------------------------
        # PREFER STARTING DIFFICULTY
        # --------------------------------------------------

        preferred = [
            q
            for q in pool
            if q.difficulty_level == starting_difficulty
        ]

        other = [
            q
            for q in pool
            if q.difficulty_level != starting_difficulty
        ]

        random.shuffle(preferred)
        random.shuffle(other)

        candidates = preferred + other

        # --------------------------------------------------
        # SELECT UNIQUE QUESTIONS
        # --------------------------------------------------

        chosen = []

        used_ids = {
            q.id
            for q in selected
        }

        for question in candidates:

            if question.id in used_ids:
                continue

            chosen.append(question)
            used_ids.add(question.id)

            if len(chosen) == required:
                break

        # --------------------------------------------------
        # FINAL TYPE CHECK
        # --------------------------------------------------

        if len(chosen) != required:

            raise ValueError(
                f"Could not select {required} unique "
                f"{question_type} questions."
            )

        selected.extend(chosen)

    # --------------------------------------------------
    # FINAL TOTAL CHECK
    # --------------------------------------------------

    if len(selected) != expected_total:

        raise ValueError(
            f"Assessment question configuration is invalid. "
            f"Expected {expected_total} questions but selected "
            f"{len(selected)}."
        )

    # --------------------------------------------------
    # RANDOMIZE FINAL ORDER
    # --------------------------------------------------

    random.shuffle(selected)

    return selected


# ==================================================
# ADMIN: LIST ACTIVE ASSESSMENTS
# ==================================================

@router.get(
    "/api/v1/admin/assessments",
    response_model=List[AssessmentResponse],
)
def admin_list_assessments(
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    assessments = (
        db.query(Assessment)
        .filter(Assessment.is_active.is_(True))
        .order_by(Assessment.id.desc())
        .all()
    )

    results = []

    for assessment in assessments:

        item = AssessmentResponse.model_validate(
            assessment
        )

        item.skill_name = (
            assessment.skill.name
            if assessment.skill
            else None
        )

        item.total_questions = (
            db.query(AssessmentQuestion)
            .filter(
                AssessmentQuestion.assessment_id == assessment.id,
                AssessmentQuestion.is_active.is_(True),
            )
            .count()
        )

        item.best_score = None

        results.append(item)

    return results


# ==================================================
# 1. LIST ASSESSMENTS
# ==================================================

@router.get(
    "/api/v1/assessments",
    response_model=List[AssessmentResponse],
)
def list_assessments(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    assessments = (
        db.query(Assessment)
        .filter(Assessment.is_active.is_(True))
        .all()
    )

    results = []

    for assessment in assessments:

        attempts = (
            db.query(AssessmentAttempt)
            .filter(
                AssessmentAttempt.assessment_id
                == assessment.id,
                AssessmentAttempt.student_id
                == profile.id,
                AssessmentAttempt.status
                == "submitted",
            )
            .all()
        )

        best_score = None

        if attempts:
            best_score = max(
                attempt.score_percentage or 0
                for attempt in attempts
            )

        item = AssessmentResponse.model_validate(
            assessment
        )

        item.skill_name = (
            assessment.skill.name
            if assessment.skill
            else None
        )

        item.total_questions = (
            db.query(AssessmentQuestion)
            .filter(
                AssessmentQuestion.assessment_id
                == assessment.id,
                AssessmentQuestion.is_active.is_(True),
            )
            .count()
        )

        item.best_score = best_score

        results.append(item)

    return results


# ==================================================
# 2. GET ASSESSMENT DETAILS
# ==================================================

@router.get(
    "/api/v1/assessments/{assessment_id}",
    response_model=AssessmentResponse,
)
def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id == assessment_id,
            Assessment.is_active.is_(True),
        )
        .first()
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found.",
        )

    item = AssessmentResponse.model_validate(
        assessment
    )

    item.skill_name = (
        assessment.skill.name
        if assessment.skill
        else None
    )

    item.total_questions = (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,
            AssessmentQuestion.is_active.is_(True),
        )
        .count()
    )

    return item


# ==================================================
# 3. ORIGINAL START ASSESSMENT
# ==================================================

@router.post(
    "/api/v1/assessments/{assessment_id}/start",
    response_model=StartAttemptResponse,
)
def start_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id == assessment_id,
            Assessment.is_active.is_(True),
        )
        .first()
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found.",
        )

    starting_difficulty = get_starting_difficulty(
        db,
        assessment.id,
        profile.id,
    )

    try:

        selected_questions = _select_mixed_questions(
            db=db,
            assessment=assessment,
            student_id=profile.id,
            starting_difficulty=starting_difficulty,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    if not selected_questions:

        raise HTTPException(
            status_code=400,
            detail="No questions are available.",
        )

    attempt = AssessmentAttempt(
        assessment_id=assessment.id,
        student_id=profile.id,
        total_questions=len(selected_questions),
        status="started",
        current_difficulty=starting_difficulty,
        highest_difficulty_reached=starting_difficulty,
    )

    try:

        db.add(attempt)
        db.flush()

        records = create_attempt_question_records(
            attempt,
            selected_questions,
        )

        db.add_all(records)

        db.commit()
        db.refresh(attempt)

    except Exception:

        db.rollback()
        raise

    return _get_saved_attempt_response(
        db,
        attempt,
    )


# ==================================================
# 4. RESUME ORIGINAL ASSESSMENT
# ==================================================

@router.get(
    "/api/v1/assessments/attempts/{attempt_id}/questions",
    response_model=StartAttemptResponse,
)
def resume_assessment(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempt = _get_owned_attempt(
        db,
        attempt_id,
        profile.id,
    )

    if attempt.status != "started":
        raise HTTPException(
            status_code=400,
            detail="This assessment attempt is not active.",
        )

    return _get_saved_attempt_response(
        db,
        attempt,
    )


# ==================================================
# 5. SUBMIT ASSESSMENT
# MCQ + CODING + DEBUGGING
# ==================================================

@router.post(
    "/api/v1/assessments/attempts/{attempt_id}/submit",
    response_model=AttemptResultResponse,
)
def submit_attempt(
    attempt_id: int,
    payload: SubmitAttemptRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempt = _get_owned_attempt(
        db,
        attempt_id,
        profile.id,
    )

    if attempt.status != "started":
        raise HTTPException(
            status_code=400,
            detail="This attempt has already been submitted.",
        )

    assigned_records = get_attempt_questions(
        db,
        attempt.id,
    )

    if not assigned_records:
        raise HTTPException(
            status_code=409,
            detail="No saved questions exist for this attempt.",
        )

    assigned_questions = {
        record.question_id: record
        for record in assigned_records
    }

    submitted_ids = [
        answer.question_id
        for answer in payload.answers
    ]

    if len(submitted_ids) != len(set(submitted_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate question answers are not allowed.",
        )

    if set(submitted_ids) != set(
        assigned_questions.keys()
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Submit exactly one answer for every "
                "assigned question."
            ),
        )

    question_map = {
        record.question_id: record.question
        for record in assigned_records
    }

    correct_count = 0
    earned_marks = 0.0
    total_marks = 0.0

    answer_records = []

    for answer in payload.answers:

        question = question_map.get(
            answer.question_id
        )

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Invalid question in submission.",
            )

        question_type = (
            question.question_type or "mcq"
        ).lower()

        marks = max(
            float(question.marks or 1),
            0.0,
        )

        total_marks += marks

        if question_type == "mcq":

            if answer.selected_option is None:
                raise HTTPException(
                    status_code=400,
                    detail="An MCQ answer is required.",
                )

            if answer.code_submission is not None:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Code cannot be submitted for "
                        "an MCQ question."
                    ),
                )

            assignment = assigned_questions[
                answer.question_id
            ]

            option_order = (
                assignment.option_order
                or ["A", "B", "C", "D"]
            )

            selected_index = (
                ord(answer.selected_option)
                - ord("A")
            )

            if (
                selected_index < 0
                or selected_index >= len(option_order)
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid MCQ option.",
                )

            original_option = (
                option_order[selected_index]
            )

            is_correct = (
                original_option
                == question.correct_option
            )

            if is_correct:
                correct_count += 1
                earned_marks += marks

            answer_records.append(
                AssessmentAnswer(
                    attempt_id=attempt.id,
                    question_id=question.id,
                    selected_option=answer.selected_option,
                    is_correct=is_correct,
                    evaluation_status="evaluated",
                    passed_tests=0,
                    total_tests=0,
                    feedback=(
                        "Correct answer."
                        if is_correct
                        else "Incorrect answer."
                    ),
                )
            )

        elif question_type in (
            "coding",
            "debugging",
        ):

            if (
                answer.code_submission is None
                or not answer.code_submission.strip()
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Code submission is required.",
                )

            if answer.selected_option is not None:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "MCQ options cannot be submitted "
                        "for coding questions."
                    ),
                )

            if not question.programming_language:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Programming language is not "
                        "configured for this question."
                    ),
                )

            test_cases = (
                question.test_cases or []
            )

            if not test_cases:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Hidden test cases are not "
                        "configured for this question."
                    ),
                )

            try:

                result = evaluate_code(
                    language=question.programming_language,
                    source_code=answer.code_submission,
                    test_cases=test_cases,
                    time_limit=2,
                    checker="trim",
                )

            except CodeExecutionError as exc:

                raise HTTPException(
                    status_code=502,
                    detail=(
                        f"Code evaluation failed: {str(exc)}"
                    ),
                )

            except Exception:

                raise HTTPException(
                    status_code=502,
                    detail=(
                        "Unexpected code evaluation error. "
                        "Please try again."
                    ),
                )

            passed = int(
                result.get("passed_tests", 0)
            )

            total = int(
                result.get(
                    "total_tests",
                    len(test_cases),
                )
            )

            if (
                total <= 0
                or passed < 0
                or passed > total
            ):
                raise HTTPException(
                    status_code=502,
                    detail=(
                        "Invalid evaluation result received."
                    ),
                )

            score = float(
                result.get(
                    "score_percentage",
                    0,
                )
            )

            if not 0 <= score <= 100:
                raise HTTPException(
                    status_code=502,
                    detail=(
                        "Invalid evaluation score received."
                    ),
                )

            is_correct = (
                result.get("verdict")
                == "accepted"
                and passed == total
            )

            if is_correct:
                correct_count += 1

            earned_marks += (
                marks * score / 100
            )

            answer_records.append(
                AssessmentAnswer(
                    attempt_id=attempt.id,
                    question_id=question.id,
                    code_submission=answer.code_submission,
                    is_correct=is_correct,
                    evaluation_status="evaluated",
                    passed_tests=passed,
                    total_tests=total,
                    execution_time_ms=None,
                    feedback=result.get(
                        "feedback",
                        "Code evaluation completed.",
                    ),
                )
            )

        else:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Question type '{question_type}' "
                    "is not supported by this submission endpoint."
                ),
            )

    score_pct = (
        round(
            (earned_marks / total_marks) * 100,
            2,
        )
        if total_marks > 0
        else 0.0
    )

    try:

        db.add_all(answer_records)

        attempt.correct_answers = correct_count

        attempt.total_questions = len(
            assigned_records
        )

        attempt.score_percentage = score_pct

        attempt.status = "submitted"

        attempt.submitted_at = datetime.now(
            timezone.utc
        )

        db.flush()

        _update_student_skill(
            db,
            attempt,
            profile,
            score_pct,
        )

        db.commit()
        db.refresh(attempt)

    except Exception:

        db.rollback()
        raise

    if score_pct < 60:

        recommendations.generate_from_low_assessment(
            db,
            profile.id,
            attempt.assessment.skill_id,
            (
                attempt.assessment.skill.name
                if attempt.assessment.skill
                else "this skill"
            ),
            score_pct,
        )

    if score_pct >= 90:

        message = (
            "Outstanding! You have demonstrated "
            "excellent mastery of this skill."
        )

    elif score_pct >= 75:

        message = (
            "Great job! You have a strong grasp "
            "of this skill."
        )

    elif score_pct >= 60:

        message = (
            "Good work. You have a solid foundational "
            "understanding."
        )

    elif score_pct >= 40:

        message = (
            "You're getting there — some core concepts "
            "need more practice."
        )

    else:

        message = (
            "This skill needs significant improvement."
        )

    next_steps = (
        [
            "Review the fundamentals and retake this assessment.",
            "Check your Recommendations page for learning resources.",
        ]
        if score_pct < 60
        else [
            "Consider applying to opportunities that value this skill.",
            "Try a related assessment to broaden your verified skill set.",
        ]
    )

    return AttemptResultResponse(
        attempt_id=attempt.id,
        assessment_title=attempt.assessment.title,
        score_percentage=score_pct,
        correct_answers=correct_count,
        total_questions=len(assigned_records),
        performance_message=message,
        recommended_next_steps=next_steps,
        submitted_at=attempt.submitted_at,
    )


# ==================================================
# 6. ADAPTIVE START
# 15 QUESTIONS, ONE AT A TIME
# ==================================================

@router.post(
    "/api/v1/assessments/{assessment_id}/start-adaptive",
    response_model=AdaptiveQuestionResponse,
)
def start_adaptive_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id == assessment_id,
            Assessment.is_active.is_(True),
        )
        .first()
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found.",
        )

    available_count = (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,
            AssessmentQuestion.is_active.is_(True),
            AssessmentQuestion.question_type
            == "mcq",
        )
        .count()
    )

    if available_count < MAX_QUESTIONS_PER_ATTEMPT:
        raise HTTPException(
            status_code=400,
            detail=(
                f"This assessment needs at least "
                f"{MAX_QUESTIONS_PER_ATTEMPT} active MCQ "
                f"questions. Currently available: "
                f"{available_count}."
            ),
        )

    starting_difficulty = get_starting_difficulty(
        db,
        assessment.id,
        profile.id,
    )

    attempt = AssessmentAttempt(
        assessment_id=assessment.id,
        student_id=profile.id,
        total_questions=MAX_QUESTIONS_PER_ATTEMPT,
        correct_answers=0,
        status="started",
        current_difficulty=starting_difficulty,
        highest_difficulty_reached=starting_difficulty,
    )

    try:

        db.add(attempt)
        db.flush()

        question = select_next_question(
            db,
            assessment.id,
            attempt.id,
            starting_difficulty,
        )

        if question is None:
            raise ValueError(
                "No suitable question is available."
            )

        record = create_attempt_question_record(
            attempt,
            question,
            1,
        )

        db.add(record)

        db.commit()

        db.refresh(attempt)
        db.refresh(record)

    except Exception:

        db.rollback()
        raise

    return AdaptiveQuestionResponse(
        attempt_id=attempt.id,
        assessment_id=assessment.id,
        question_number=1,
        total_questions=MAX_QUESTIONS_PER_ATTEMPT,
        current_difficulty=attempt.current_difficulty,
        highest_difficulty_reached=(
            attempt.highest_difficulty_reached
        ),
        question=_get_question_response(
            question,
            record.option_order,
        ),
        completed=False,
    )


# ==================================================
# 7. GET CURRENT ADAPTIVE QUESTION
# ==================================================

@router.get(
    "/api/v1/assessments/attempts/{attempt_id}/current",
    response_model=AdaptiveQuestionResponse,
)
def get_adaptive_current_question(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempt = _get_owned_attempt(
        db,
        attempt_id,
        profile.id,
    )

    if attempt.status == "submitted":

        return AdaptiveQuestionResponse(
            attempt_id=attempt.id,
            assessment_id=attempt.assessment_id,
            question_number=attempt.total_questions,
            total_questions=MAX_QUESTIONS_PER_ATTEMPT,
            current_difficulty=(
                attempt.current_difficulty
                or "basic"
            ),
            highest_difficulty_reached=(
                attempt.highest_difficulty_reached
                or "basic"
            ),
            question=None,
            completed=True,
        )

    records = get_attempt_questions(
        db,
        attempt.id,
    )

    answered_ids = {
        answer.question_id
        for answer in attempt.answers
    }

    current_record = next(
        (
            record
            for record in records
            if record.question_id
            not in answered_ids
        ),
        None,
    )

    if current_record is None:

        raise HTTPException(
            status_code=409,
            detail="No current question is assigned.",
        )

    return AdaptiveQuestionResponse(
        attempt_id=attempt.id,
        assessment_id=attempt.assessment_id,
        question_number=current_record.question_order,
        total_questions=MAX_QUESTIONS_PER_ATTEMPT,
        current_difficulty=(
            attempt.current_difficulty
            or "basic"
        ),
        highest_difficulty_reached=(
            attempt.highest_difficulty_reached
            or "basic"
        ),
        question=_get_question_response(
            current_record.question,
            current_record.option_order,
        ),
        completed=False,
    )


# ==================================================
# 8. SUBMIT ONE ANSWER AND ADAPT
# ==================================================

@router.post(
    "/api/v1/assessments/attempts/{attempt_id}/answer",
    response_model=AdaptiveAnswerResponse,
)
def submit_adaptive_answer(
    attempt_id: int,
    payload: AdaptiveAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempt = _get_owned_attempt(
        db,
        attempt_id,
        profile.id,
    )

    if attempt.status != "started":

        raise HTTPException(
            status_code=400,
            detail="This assessment is already completed.",
        )

    records = get_attempt_questions(
        db,
        attempt.id,
    )

    answered_ids = {
        answer.question_id
        for answer in attempt.answers
    }

    current_record = next(
        (
            record
            for record in records
            if record.question_id
            not in answered_ids
        ),
        None,
    )

    if current_record is None:

        raise HTTPException(
            status_code=409,
            detail="There is no unanswered question.",
        )

    if (
        current_record.question_id
        != payload.question_id
    ):

        raise HTTPException(
            status_code=400,
            detail="Answer the currently assigned question.",
        )

    question = current_record.question

    if (
        not question
        or question.question_type != "mcq"
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Only MCQ questions are supported "
                "by this endpoint."
            ),
        )

    option_order = (
        current_record.option_order
        or ["A", "B", "C", "D"]
    )

    selected_index = (
        ord(payload.selected_option)
        - ord("A")
    )

    if (
        selected_index < 0
        or selected_index >= len(option_order)
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid MCQ option.",
        )

    original_option = (
        option_order[selected_index]
    )

    is_correct = (
        original_option
        == question.correct_option
    )

    previous_difficulty = (
        attempt.current_difficulty
        or "basic"
    )

    new_difficulty = adjust_difficulty(
        previous_difficulty,
        is_correct,
    )

    answered_count = (
        len(answered_ids) + 1
    )

    correct_count = (
        attempt.correct_answers or 0
    ) + (
        1 if is_correct else 0
    )

    completed = (
        answered_count
        >= MAX_QUESTIONS_PER_ATTEMPT
    )

    try:

        answer_record = AssessmentAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_option=payload.selected_option,
            is_correct=is_correct,
            evaluation_status="evaluated",
        )

        db.add(answer_record)

        db.flush()

        attempt.correct_answers = correct_count
        attempt.current_difficulty = new_difficulty

        previous_highest = (
            attempt.highest_difficulty_reached
            or "basic"
        )

        if (
            DIFFICULTY_LEVELS.index(
                new_difficulty
            )
            >
            DIFFICULTY_LEVELS.index(
                previous_highest
            )
        ):

            attempt.highest_difficulty_reached = (
                new_difficulty
            )

        if completed:

            attempt.status = "submitted"

            attempt.total_questions = (
                answered_count
            )

            attempt.score_percentage = round(
                (
                    correct_count
                    / answered_count
                ) * 100,
                2,
            )

            attempt.submitted_at = (
                datetime.now(timezone.utc)
            )

            db.flush()

            _update_student_skill(
                db,
                attempt,
                profile,
                attempt.score_percentage,
            )

        else:

            next_question = select_next_question(
                db=db,
                assessment_id=attempt.assessment_id,
                attempt_id=attempt.id,
                current_difficulty=new_difficulty,
            )

            if next_question is None:

                raise ValueError(
                    "No unused questions are available. "
                    "Add more active MCQs to this assessment."
                )

            next_record = (
                create_attempt_question_record(
                    attempt,
                    next_question,
                    answered_count + 1,
                )
            )

            db.add(next_record)

        db.commit()
        db.refresh(attempt)

    except Exception:

        db.rollback()
        raise

    if (
        completed
        and attempt.score_percentage < 60
    ):

        recommendations.generate_from_low_assessment(
            db,
            profile.id,
            attempt.assessment.skill_id,
            (
                attempt.assessment.skill.name
                if attempt.assessment.skill
                else "this skill"
            ),
            attempt.score_percentage,
        )

    return AdaptiveAnswerResponse(
        attempt_id=attempt.id,
        question_id=question.id,
        is_correct=is_correct,
        explanation=question.explanation,
        previous_difficulty=previous_difficulty,
        current_difficulty=(
            attempt.current_difficulty
        ),
        highest_difficulty_reached=(
            attempt.highest_difficulty_reached
            or "basic"
        ),
        questions_answered=answered_count,
        total_questions=MAX_QUESTIONS_PER_ATTEMPT,
        completed=completed,
    )


# ==================================================
# 9. STUDENT ATTEMPT HISTORY
# ==================================================

@router.get(
    "/api/v1/assessments/me/attempts",
    response_model=List[AttemptHistoryResponse],
)
def my_attempts(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempts = (
        db.query(AssessmentAttempt)
        .filter(
            AssessmentAttempt.student_id
            == profile.id
        )
        .order_by(
            AssessmentAttempt.started_at.desc()
        )
        .all()
    )

    results = []

    for attempt in attempts:

        item = AttemptHistoryResponse.model_validate(
            attempt
        )

        item.assessment_title = (
            attempt.assessment.title
            if attempt.assessment
            else None
        )

        results.append(item)

    return results


# ==================================================
# 10. GET ATTEMPT RESULT
# ==================================================

@router.get(
    "/api/v1/assessments/me/attempts/{attempt_id}/result",
    response_model=AttemptResultResponse,
)
def get_attempt_result(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student),
):
    profile = _get_student_profile(
        db,
        current_user.id,
    )

    attempt = _get_owned_attempt(
        db,
        attempt_id,
        profile.id,
    )

    if attempt.status != "submitted":

        raise HTTPException(
            status_code=400,
            detail=(
                "This assessment has not been "
                "submitted yet."
            ),
        )

    score = (
        attempt.score_percentage or 0
    )

    if score >= 90:

        message = (
            "Outstanding performance!"
        )

    elif score >= 75:

        message = (
            "Great job! You have a strong "
            "understanding."
        )

    elif score >= 60:

        message = (
            "Good work. Keep improving "
            "your skills."
        )

    elif score >= 40:

        message = (
            "You need more practice with "
            "some concepts."
        )

    else:

        message = (
            "Review the fundamentals and "
            "practice again."
        )

    return AttemptResultResponse(
        attempt_id=attempt.id,
        assessment_title=attempt.assessment.title,
        score_percentage=score,
        correct_answers=attempt.correct_answers,
        total_questions=attempt.total_questions,
        performance_message=message,
        recommended_next_steps=[
            "Review your weak topics.",
            "Practice more questions.",
            "Try another assessment to improve your skills.",
        ],
        submitted_at=attempt.submitted_at,
    )


# ==================================================
# 11. ADMIN: CREATE ASSESSMENT
# ==================================================

@router.post(
    "/api/v1/admin/assessments",
    response_model=AssessmentResponse,
    status_code=201,
)
def admin_create_assessment(
    payload: AssessmentCreateAdmin,
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    skill = (
        db.query(Skill)
        .filter(
            Skill.id == payload.skill_id
        )
        .first()
    )

    if not skill:

        raise HTTPException(
            status_code=404,
            detail="Skill not found.",
        )

    assessment = Assessment(
        title=payload.title,
        skill_id=payload.skill_id,
        description=payload.description,
        difficulty=payload.difficulty,
        duration_minutes=payload.duration_minutes,
    )

    try:

        db.add(assessment)
        db.flush()

        for question_data in payload.questions:

            db.add(
                AssessmentQuestion(
                    assessment_id=assessment.id,
                    **question_data.model_dump(),
                )
            )

        db.commit()
        db.refresh(assessment)

    except Exception:

        db.rollback()
        raise

    item = AssessmentResponse.model_validate(
        assessment
    )

    item.skill_name = skill.name

    item.total_questions = (
        len(assessment.questions)
    )

    return item


# ==================================================
# 12. ADMIN: UPDATE ASSESSMENT
# ==================================================

@router.put(
    "/api/v1/admin/assessments/{assessment_id}",
    response_model=AssessmentResponse,
)
def admin_update_assessment(
    assessment_id: int,
    payload: AssessmentCreateAdmin,
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id == assessment_id
        )
        .first()
    )

    if not assessment:

        raise HTTPException(
            status_code=404,
            detail="Assessment not found.",
        )

    skill = (
        db.query(Skill)
        .filter(
            Skill.id == payload.skill_id
        )
        .first()
    )

    if not skill:

        raise HTTPException(
            status_code=404,
            detail="Skill not found.",
        )

    if (
        payload.questions
        and assessment.attempts
    ):

        raise HTTPException(
            status_code=409,
            detail=(
                "This assessment already has attempts. "
                "Create a new assessment instead of "
                "replacing questions."
            ),
        )

    assessment.title = payload.title
    assessment.skill_id = payload.skill_id
    assessment.description = payload.description
    assessment.difficulty = payload.difficulty
    assessment.duration_minutes = (
        payload.duration_minutes
    )

    try:

        if payload.questions:

            for question in assessment.questions:
                db.delete(question)

            db.flush()

            for question_data in payload.questions:

                db.add(
                    AssessmentQuestion(
                        assessment_id=assessment.id,
                        **question_data.model_dump(),
                    )
                )

        db.commit()
        db.refresh(assessment)

    except Exception:

        db.rollback()
        raise

    item = AssessmentResponse.model_validate(
        assessment
    )

    item.skill_name = skill.name

    item.total_questions = (
        len(assessment.questions)
    )

    return item


# ==================================================
# 13. ADMIN: DEACTIVATE ASSESSMENT
# ==================================================

@router.delete(
    "/api/v1/admin/assessments/{assessment_id}",
    status_code=204,
)
def admin_delete_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    assessment = (
        db.query(Assessment)
        .filter(
            Assessment.id == assessment_id
        )
        .first()
    )

    if not assessment:

        raise HTTPException(
            status_code=404,
            detail="Assessment not found.",
        )

    assessment.is_active = False

    db.commit()