import random

from sqlalchemy.orm import Session

from app.models.assessment import (
    Assessment,
    AssessmentQuestion,
    AssessmentAttempt,
    AssessmentAttemptQuestion,
    AssessmentAnswer,
)


DIFFICULTY_LEVELS = [
    "basic",
    "intermediate",
    "advanced",
]

ADVANCE_THRESHOLD = 80
REMAIN_THRESHOLD = 50

MAX_QUESTIONS_PER_ATTEMPT = 15

# Concept mastery thresholds
WEAK_CONCEPT_THRESHOLD = 60
MEDIUM_CONCEPT_THRESHOLD = 75


# --------------------------------------------------
# 1. VALIDATE DIFFICULTY
# --------------------------------------------------

def normalize_difficulty(difficulty: str) -> str:
    if difficulty not in DIFFICULTY_LEVELS:
        return "basic"

    return difficulty


# --------------------------------------------------
# 2. STARTING DIFFICULTY
# --------------------------------------------------

def get_starting_difficulty(
    db: Session,
    assessment_id: int,
    student_id: int,
) -> str:

    previous_attempt = (
        db.query(AssessmentAttempt)
        .filter(
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.student_id == student_id,
            AssessmentAttempt.status == "submitted",
        )
        .order_by(
            AssessmentAttempt.submitted_at.desc()
        )
        .first()
    )

    if not previous_attempt:
        return "basic"

    score = previous_attempt.score_percentage or 0

    if score >= ADVANCE_THRESHOLD:
        return "advanced"

    if score >= REMAIN_THRESHOLD:
        return "intermediate"

    return "basic"


# --------------------------------------------------
# 3. ADAPT DIFFICULTY AFTER EVERY ANSWER
# --------------------------------------------------

def adjust_difficulty(
    current_difficulty: str,
    is_correct: bool,
) -> str:

    current_difficulty = normalize_difficulty(
        current_difficulty
    )

    current_index = DIFFICULTY_LEVELS.index(
        current_difficulty
    )

    if is_correct:
        current_index = min(
            current_index + 1,
            len(DIFFICULTY_LEVELS) - 1,
        )
    else:
        current_index = max(
            current_index - 1,
            0,
        )

    return DIFFICULTY_LEVELS[current_index]


# --------------------------------------------------
# 4. GET PREVIOUSLY SEEN QUESTIONS
# --------------------------------------------------

def get_seen_question_ids(
    db: Session,
    assessment_id: int,
    student_id: int,
) -> set:

    rows = (
        db.query(
            AssessmentAttemptQuestion.question_id
        )
        .join(
            AssessmentAttempt,
            AssessmentAttemptQuestion.attempt_id
            == AssessmentAttempt.id,
        )
        .filter(
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.student_id == student_id,
        )
        .distinct()
        .all()
    )

    return {
        row[0]
        for row in rows
    }


# --------------------------------------------------
# 5. GET QUESTIONS ASSIGNED TO AN ATTEMPT
# --------------------------------------------------

def get_attempt_questions(
    db: Session,
    attempt_id: int,
) -> list:

    return (
        db.query(AssessmentAttemptQuestion)
        .filter(
            AssessmentAttemptQuestion.attempt_id == attempt_id
        )
        .order_by(
            AssessmentAttemptQuestion.question_order
        )
        .all()
    )


# --------------------------------------------------
# 6. CONCEPT KEY
# --------------------------------------------------

def _get_concept(question: AssessmentQuestion) -> str:
    """
    Use subtopic as the concept when available.

    Example:

    topic    = SQL
    subtopic = JOINs

    Concept = JOINs

    If subtopic is unavailable, topic is used.
    """

    subtopic = (
        str(question.subtopic).strip()
        if question.subtopic
        else ""
    )

    topic = (
        str(question.topic).strip()
        if question.topic
        else ""
    )

    return subtopic or topic or "General"


# --------------------------------------------------
# 7. GET CONCEPT PERFORMANCE
# --------------------------------------------------

def get_concept_performance(
    db: Session,
    assessment_id: int,
    student_id: int,
) -> dict:
    """
    Calculate the student's performance for every concept.

    Returns:

    {
        "JOINs": {
            "topic": "SQL",
            "subtopic": "JOINs",
            "attempts": 5,
            "correct": 2,
            "total": 5,
            "mastery": 40.0
        }
    }
    """

    rows = (
        db.query(
            AssessmentAnswer,
            AssessmentQuestion,
        )
        .join(
            AssessmentQuestion,
            AssessmentAnswer.question_id
            == AssessmentQuestion.id,
        )
        .join(
            AssessmentAttempt,
            AssessmentAnswer.attempt_id
            == AssessmentAttempt.id,
        )
        .filter(
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.student_id == student_id,
        )
        .all()
    )

    performance = {}

    for answer, question in rows:

        concept = _get_concept(question)

        if concept not in performance:
            performance[concept] = {
                "topic": question.topic,
                "subtopic": question.subtopic,
                "attempts": 0,
                "correct": 0,
                "total": 0,
                "mastery": 0.0,
            }

        item = performance[concept]

        item["total"] += 1

        if answer.is_correct:
            item["correct"] += 1

    for concept, item in performance.items():

        if item["total"] > 0:
            item["mastery"] = round(
                (
                    item["correct"]
                    / item["total"]
                ) * 100,
                2,
            )

        item["attempts"] = item["total"]

    return performance


# --------------------------------------------------
# 8. GET WEAK CONCEPTS
# --------------------------------------------------

def get_weak_concepts(
    db: Session,
    assessment_id: int,
    student_id: int,
    limit: int = 3,
) -> list:
    """
    Return concepts ordered from weakest to strongest.

    Example:

    [
        {
            "concept": "JOINs",
            "mastery": 32.0,
            "topic": "SQL",
            "subtopic": "JOINs"
        },
        {
            "concept": "Subqueries",
            "mastery": 48.0,
            "topic": "SQL",
            "subtopic": "Subqueries"
        }
    ]
    """

    performance = get_concept_performance(
        db,
        assessment_id,
        student_id,
    )

    concepts = []

    for concept, data in performance.items():

        concepts.append({
            "concept": concept,
            "topic": data["topic"],
            "subtopic": data["subtopic"],
            "mastery": data["mastery"],
            "attempts": data["attempts"],
            "correct": data["correct"],
            "total": data["total"],
        })

    concepts.sort(
        key=lambda item: (
            item["mastery"],
            -item["total"],
        )
    )

    return concepts[:limit]


# --------------------------------------------------
# 9. GET CURRENT ATTEMPT
# --------------------------------------------------

def _get_attempt(
    db: Session,
    attempt_id: int,
):
    return (
        db.query(AssessmentAttempt)
        .filter(
            AssessmentAttempt.id == attempt_id
        )
        .first()
    )


# --------------------------------------------------
# 10. SELECT QUESTION BY CONCEPT
# --------------------------------------------------

def select_next_question_by_concept(
    db: Session,
    assessment_id: int,
    attempt_id: int,
    current_difficulty: str,
):
    """
    Select the next question using BOTH:

    1. Weak concept
    2. Current adaptive difficulty

    Concept takes priority.

    Example:

    Weak concept = JOINs
    Current difficulty = basic

    → select a basic JOIN question.

    If no basic JOIN question exists:

    → select the nearest difficulty JOIN question.

    If no JOIN question exists:

    → fall back to normal difficulty selection.
    """

    current_difficulty = normalize_difficulty(
        current_difficulty
    )

    attempt = _get_attempt(
        db,
        attempt_id,
    )

    if not attempt:
        return None

    student_id = attempt.student_id

    # ------------------------------------------
    # QUESTIONS ALREADY ASSIGNED
    # ------------------------------------------

    assigned_records = get_attempt_questions(
        db,
        attempt_id,
    )

    assigned_ids = {
        record.question_id
        for record in assigned_records
    }

    # ------------------------------------------
    # ALL AVAILABLE QUESTIONS
    # ------------------------------------------

    all_questions = (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id == assessment_id,
            AssessmentQuestion.is_active.is_(True),
            AssessmentQuestion.question_type == "mcq",
            AssessmentQuestion.difficulty_level.in_(
                DIFFICULTY_LEVELS
            ),
        )
        .all()
    )

    available_questions = [
        question
        for question in all_questions
        if question.id not in assigned_ids
    ]

    if not available_questions:
        return None

    # ------------------------------------------
    # FIND WEAK CONCEPTS
    # ------------------------------------------

    weak_concepts = get_weak_concepts(
        db,
        assessment_id,
        student_id,
        limit=3,
    )

    # ------------------------------------------
    # TRY WEAK CONCEPT FIRST
    # ------------------------------------------

    for weak in weak_concepts:

        weak_concept = weak["concept"]

        concept_questions = [
            question
            for question in available_questions
            if _get_concept(question)
            == weak_concept
        ]

        if not concept_questions:
            continue

        # First preference:
        # weak concept + current difficulty

        difficulty_questions = [
            question
            for question in concept_questions
            if question.difficulty_level
            == current_difficulty
        ]

        if difficulty_questions:
            return random.choice(
                difficulty_questions
            )

        # Second preference:
        # weak concept + nearest difficulty

        current_index = DIFFICULTY_LEVELS.index(
            current_difficulty
        )

        available_levels = {
            question.difficulty_level
            for question in concept_questions
        }

        nearest_level = min(
            available_levels,
            key=lambda level: abs(
                DIFFICULTY_LEVELS.index(level)
                - current_index
            ),
        )

        nearest_questions = [
            question
            for question in concept_questions
            if question.difficulty_level
            == nearest_level
        ]

        if nearest_questions:
            return random.choice(
                nearest_questions
            )

    # ------------------------------------------
    # FALLBACK TO NORMAL DIFFICULTY ADAPTATION
    # ------------------------------------------

    candidates = [
        question
        for question in available_questions
        if question.difficulty_level
        == current_difficulty
    ]

    if candidates:
        return random.choice(candidates)

    # ------------------------------------------
    # NEAREST AVAILABLE DIFFICULTY
    # ------------------------------------------

    current_index = DIFFICULTY_LEVELS.index(
        current_difficulty
    )

    available_levels = {
        question.difficulty_level
        for question in available_questions
    }

    nearest_level = min(
        available_levels,
        key=lambda level: abs(
            DIFFICULTY_LEVELS.index(level)
            - current_index
        ),
    )

    candidates = [
        question
        for question in available_questions
        if question.difficulty_level
        == nearest_level
    ]

    return random.choice(candidates)


# --------------------------------------------------
# 11. EXISTING SELECTOR
# --------------------------------------------------

def select_next_question(
    db: Session,
    assessment_id: int,
    attempt_id: int,
    current_difficulty: str,
):
    """
    Existing public function preserved.

    Internally it now uses concept-aware selection.
    """

    return select_next_question_by_concept(
        db=db,
        assessment_id=assessment_id,
        attempt_id=attempt_id,
        current_difficulty=current_difficulty,
    )


# --------------------------------------------------
# 12. CREATE ONE QUESTION ASSIGNMENT
# --------------------------------------------------

def create_attempt_question_record(
    attempt: AssessmentAttempt,
    question: AssessmentQuestion,
    question_order: int,
) -> AssessmentAttemptQuestion:

    option_order = None

    if question.question_type == "mcq":
        option_order = [
            "A",
            "B",
            "C",
            "D",
        ]

        random.shuffle(option_order)

    return AssessmentAttemptQuestion(
        attempt_id=attempt.id,
        question_id=question.id,
        question_order=question_order,
        difficulty_at_assignment=question.difficulty_level,
        option_order=option_order,
    )


# --------------------------------------------------
# 13. ORIGINAL DIFFICULTY DISTRIBUTION
# --------------------------------------------------

def get_difficulty_distribution(
    starting_difficulty: str,
    question_count: int,
) -> list:

    starting_difficulty = normalize_difficulty(
        starting_difficulty
    )

    if starting_difficulty == "advanced":

        distribution = (
            ["advanced"] * 6
            + ["intermediate"] * 4
        )

    elif starting_difficulty == "intermediate":

        distribution = (
            ["intermediate"] * 6
            + ["basic"] * 2
            + ["advanced"] * 2
        )

    else:

        distribution = (
            ["basic"] * 6
            + ["intermediate"] * 3
            + ["advanced"] * 1
        )

    distribution = distribution[:question_count]

    if len(distribution) < question_count:

        distribution.extend(
            [starting_difficulty]
            * (
                question_count
                - len(distribution)
            )
        )

    random.shuffle(distribution)

    return distribution


# --------------------------------------------------
# 14. ORIGINAL MULTI-QUESTION SELECTOR
# --------------------------------------------------

def select_questions(
    db: Session,
    assessment: Assessment,
    student_id: int,
    question_count: int = 10,
    starting_difficulty: str = "basic",
) -> list:

    if question_count <= 0:
        raise ValueError(
            "Question count must be greater than zero."
        )

    starting_difficulty = normalize_difficulty(
        starting_difficulty
    )

    all_questions = (
        db.query(AssessmentQuestion)
        .filter(
            AssessmentQuestion.assessment_id
            == assessment.id,
            AssessmentQuestion.is_active.is_(True),
            AssessmentQuestion.question_type
            == "mcq",
            AssessmentQuestion.difficulty_level.in_(
                DIFFICULTY_LEVELS
            ),
        )
        .all()
    )

    if len(all_questions) < question_count:

        raise ValueError(
            f"This assessment requires "
            f"{question_count} active MCQ "
            f"questions, but only "
            f"{len(all_questions)} are available."
        )

    seen_ids = get_seen_question_ids(
        db,
        assessment.id,
        student_id,
    )

    unseen = [
        question
        for question in all_questions
        if question.id not in seen_ids
    ]

    pool = (
        unseen
        if len(unseen) >= question_count
        else all_questions
    )

    selected = []

    distribution = get_difficulty_distribution(
        starting_difficulty,
        question_count,
    )

    for difficulty in distribution:

        selected_ids = {
            item.id
            for item in selected
        }

        candidates = [
            question
            for question in pool
            if question.difficulty_level
            == difficulty
            and question.id not in selected_ids
        ]

        if not candidates:

            candidates = [
                question
                for question in pool
                if question.id not in selected_ids
            ]

        if not candidates:
            break

        selected.append(
            random.choice(candidates)
        )

    if len(selected) != question_count:

        raise ValueError(
            "Unable to select the requested "
            "number of unique questions."
        )

    return selected


# --------------------------------------------------
# 15. CREATE MULTIPLE QUESTION ASSIGNMENTS
# --------------------------------------------------

def create_attempt_question_records(
    attempt: AssessmentAttempt,
    questions: list,
) -> list:

    return [
        create_attempt_question_record(
            attempt,
            question,
            index + 1,
        )
        for index, question
        in enumerate(questions)
    ]