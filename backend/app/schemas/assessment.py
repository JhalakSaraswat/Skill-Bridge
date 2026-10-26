from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, field_validator


class AssessmentResponse(BaseModel):
    id: int
    title: str
    skill_id: int
    skill_name: Optional[str] = None
    description: Optional[str]
    difficulty: str
    duration_minutes: int
    total_questions: Optional[int] = None
    best_score: Optional[float] = None

    class Config:
        from_attributes = True


class QuestionForAttempt(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    class Config:
        from_attributes = True


class AssessmentDetailResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    difficulty: str
    duration_minutes: int
    questions: List[QuestionForAttempt]

    class Config:
        from_attributes = True


class StartAttemptResponse(BaseModel):
    attempt_id: int
    assessment_id: int
    questions: List[QuestionForAttempt]
    started_at: datetime


class AnswerSubmit(BaseModel):
    question_id: int
    selected_option: str

    @field_validator("selected_option")
    @classmethod
    def val_option(cls, v):
        if v.upper() not in ["A", "B", "C", "D"]:
            raise ValueError("selected_option must be one of A, B, C, D")
        return v.upper()


class SubmitAttemptRequest(BaseModel):
    answers: List[AnswerSubmit]


class AttemptResultResponse(BaseModel):
    attempt_id: int
    assessment_title: str
    score_percentage: float
    correct_answers: int
    total_questions: int
    performance_message: str
    recommended_next_steps: List[str]
    submitted_at: Optional[datetime]

    class Config:
        from_attributes = True


class AttemptHistoryResponse(BaseModel):
    id: int
    assessment_id: int
    assessment_title: Optional[str] = None
    score_percentage: Optional[float]
    correct_answers: int
    total_questions: int
    status: str
    started_at: datetime
    submitted_at: Optional[datetime]

    class Config:
        from_attributes = True


class AssessmentQuestionAdmin(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    explanation: Optional[str] = None


class AssessmentCreateAdmin(BaseModel):
    title: str
    skill_id: int
    description: Optional[str] = None
    difficulty: str = "beginner"
    duration_minutes: int = 15
    questions: List[AssessmentQuestionAdmin] = []
