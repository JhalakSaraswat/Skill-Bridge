
from typing import Optional, List, Literal
from datetime import datetime

from pydantic import BaseModel, Field, field_validator, model_validator


# --------------------------------------------------
# ASSESSMENT RESPONSE
# --------------------------------------------------

class AssessmentResponse(BaseModel):
    id: int
    title: str
    skill_id: int
    skill_name: Optional[str] = None
    description: Optional[str] = None
    difficulty: str
    duration_minutes: int
    total_questions: Optional[int] = None
    best_score: Optional[float] = None

    class Config:
        from_attributes = True


# --------------------------------------------------
# STUDENT QUESTION RESPONSE
# Correct answers and hidden test cases are excluded.
# --------------------------------------------------

class QuestionForAttempt(BaseModel):
    id: int
    question_text: str

    question_type: str = "mcq"
    difficulty_level: str = "basic"
    topic: Optional[str] = None
    subtopic: Optional[str] = None
    marks: int = 1

    # MCQ options
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None

    # Coding information
    programming_language: Optional[str] = None
    starter_code: Optional[str] = None
    sample_input: Optional[str] = None
    sample_output: Optional[str] = None

    class Config:
        from_attributes = True


class AssessmentDetailResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    difficulty: str
    duration_minutes: int
    questions: List[QuestionForAttempt] = []

    class Config:
        from_attributes = True


# --------------------------------------------------
# START ASSESSMENT
# --------------------------------------------------

class StartAttemptResponse(BaseModel):
    attempt_id: int
    assessment_id: int
    questions: List[QuestionForAttempt]
    started_at: datetime
    current_difficulty: str = "basic"


# --------------------------------------------------
# ANSWER SUBMISSION
# Supports MCQ and coding questions.
# --------------------------------------------------

class AnswerSubmit(BaseModel):
    question_id: int

    selected_option: Optional[str] = None
    code_submission: Optional[str] = None

    @field_validator("selected_option")
    @classmethod
    def validate_option(cls, value):
        if value is None:
            return None

        value = value.upper().strip()

        if value not in ["A", "B", "C", "D"]:
            raise ValueError(
                "selected_option must be A, B, C or D"
            )

        return value

    @model_validator(mode="after")
    def validate_answer_type(self):
        if self.selected_option is None and self.code_submission is None:
            raise ValueError(
                "Provide either an MCQ answer or a code submission."
            )

        if self.selected_option is not None and self.code_submission is not None:
            raise ValueError(
                "Provide only one answer type per question."
            )

        return self


class SubmitAttemptRequest(BaseModel):
    answers: List[AnswerSubmit] = Field(default_factory=list)


# --------------------------------------------------
# CODING EVALUATION RESPONSE
# --------------------------------------------------

class CodingEvaluationResponse(BaseModel):
    question_id: int
    evaluation_status: str
    passed_tests: int
    total_tests: int
    score_percentage: float
    execution_time_ms: Optional[float] = None
    feedback: Optional[str] = None


# --------------------------------------------------
# ASSESSMENT RESULT
# --------------------------------------------------

class AttemptResultResponse(BaseModel):
    attempt_id: int
    assessment_title: str

    score_percentage: float
    correct_answers: int
    total_questions: int

    performance_message: str
    recommended_next_steps: List[str]

    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --------------------------------------------------
# ASSESSMENT HISTORY
# --------------------------------------------------

class AttemptHistoryResponse(BaseModel):
    id: int
    assessment_id: int
    assessment_title: Optional[str] = None

    score_percentage: Optional[float] = None
    correct_answers: int
    total_questions: int

    status: str
    started_at: datetime
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --------------------------------------------------
# ADMIN QUESTION CREATION
# --------------------------------------------------

class AssessmentQuestionAdmin(BaseModel):
    question_text: str

    question_type: Literal[
        "mcq",
        "coding",
        "debugging",
        "sql"
    ] = "mcq"

    difficulty_level: Literal[
        "basic",
        "intermediate",
        "advanced"
    ] = "basic"

    topic: Optional[str] = None
    subtopic: Optional[str] = None

    marks: int = 1

    # MCQ fields
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_option: Optional[str] = None

    explanation: Optional[str] = None

    # Coding fields
    programming_language: Optional[str] = None
    starter_code: Optional[str] = None
    sample_input: Optional[str] = None
    sample_output: Optional[str] = None

    # Admin-only hidden test cases
    test_cases: Optional[List[dict]] = None

    @field_validator("correct_option")
    @classmethod
    def validate_correct_option(cls, value):
        if value is None:
            return None

        value = value.upper().strip()

        if value not in ["A", "B", "C", "D"]:
            raise ValueError(
                "correct_option must be A, B, C or D"
            )

        return value

    @model_validator(mode="after")
    def validate_question(self):
        if self.marks < 1:
            raise ValueError("marks must be at least 1")

        if self.question_type == "mcq":
            options = [
                self.option_a,
                self.option_b,
                self.option_c,
                self.option_d
            ]

            if any(not option for option in options):
                raise ValueError(
                    "MCQ questions require all four options."
                )

            if not self.correct_option:
                raise ValueError(
                    "MCQ questions require a correct_option."
                )

        else:
            if self.question_type in ["coding", "debugging"] and not self.programming_language:
                raise ValueError(
                    "Coding and debugging questions require a programming language."
                )

            if self.question_type == "sql":
                self.programming_language = "sql"

        return self


# --------------------------------------------------
# ADMIN ASSESSMENT CREATION
# --------------------------------------------------

class AssessmentCreateAdmin(BaseModel):
    title: str
    skill_id: int
    description: Optional[str] = None

    difficulty: str = "beginner"
    duration_minutes: int = 15

    questions: List[AssessmentQuestionAdmin] = Field(
        default_factory=list
    )

# --------------------------------------------------
# ADAPTIVE ASSESSMENT SCHEMAS
# --------------------------------------------------

class AdaptiveQuestionResponse(BaseModel):
    attempt_id: int
    assessment_id: int
    question_number: int
    total_questions: int
    current_difficulty: str
    highest_difficulty_reached: str
    question: Optional[QuestionForAttempt] = None
    completed: bool = False


class AdaptiveAnswerRequest(BaseModel):
    question_id: int
    selected_option: str

    @field_validator("selected_option")
    @classmethod
    def validate_selected_option(cls, value):
        value = value.upper().strip()

        if value not in ["A", "B", "C", "D"]:
            raise ValueError(
                "Answer must be A, B, C or D."
            )

        return value


class AdaptiveAnswerResponse(BaseModel):
    attempt_id: int
    question_id: int
    is_correct: bool
    explanation: Optional[str] = None
    previous_difficulty: str
    current_difficulty: str
    highest_difficulty_reached: str
    questions_answered: int
    total_questions: int
    completed: bool


class AdaptiveAttemptResultResponse(BaseModel):
    attempt_id: int
    assessment_title: str
    score_percentage: float
    correct_answers: int
    total_questions: int
    highest_difficulty_reached: str
    submitted_at: Optional[datetime] = None
