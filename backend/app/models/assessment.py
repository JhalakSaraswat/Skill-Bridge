
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey,
    Text, Float, JSON, UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    description = Column(Text)
    difficulty = Column(String(30), default="beginner")
    duration_minutes = Column(Integer, default=15)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    skill = relationship("Skill")
    questions = relationship(
        "AssessmentQuestion",
        back_populates="assessment",
        cascade="all, delete-orphan"
    )
    attempts = relationship(
        "AssessmentAttempt",
        back_populates="assessment",
        cascade="all, delete-orphan"
    )


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(
        Integer,
        ForeignKey("assessments.id"),
        nullable=False
    )

    question_text = Column(Text, nullable=False)

    # MCQ options. These are nullable for coding and debugging questions.
    option_a = Column(String(300), nullable=True)
    option_b = Column(String(300), nullable=True)
    option_c = Column(String(300), nullable=True)
    option_d = Column(String(300), nullable=True)
    correct_option = Column(String(1), nullable=True)

    explanation = Column(Text)

    # New question classification fields
    question_type = Column(String(30), default="mcq", nullable=False)
    difficulty_level = Column(String(30), default="basic", nullable=False)
    topic = Column(String(150), nullable=True)
    subtopic = Column(String(150), nullable=True)
    marks = Column(Integer, default=1)

    # Coding and debugging fields
    programming_language = Column(String(30), nullable=True)
    starter_code = Column(Text, nullable=True)
    sample_input = Column(Text, nullable=True)
    sample_output = Column(Text, nullable=True)

    # Hidden test cases must never be returned in student API responses.
    test_cases = Column(JSON, nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assessment = relationship("Assessment", back_populates="questions")
    attempt_questions = relationship(
        "AssessmentAttemptQuestion",
        back_populates="question"
    )


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(
        Integer,
        ForeignKey("assessments.id"),
        nullable=False
    )
    student_id = Column(
        Integer,
        ForeignKey("student_profiles.id"),
        nullable=False
    )

    score_percentage = Column(Float, nullable=True)
    correct_answers = Column(Integer, default=0)
    total_questions = Column(Integer, default=0)

    status = Column(String(20), default="started")
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    submitted_at = Column(DateTime(timezone=True), nullable=True)

    # Adaptive assessment tracking
    current_difficulty = Column(String(30), default="basic")
    highest_difficulty_reached = Column(String(30), default="basic")

    assessment = relationship("Assessment", back_populates="attempts")
    student = relationship("StudentProfile")

    answers = relationship(
        "AssessmentAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan"
    )

    assigned_questions = relationship(
        "AssessmentAttemptQuestion",
        back_populates="attempt",
        cascade="all, delete-orphan",
        order_by="AssessmentAttemptQuestion.question_order"
    )


class AssessmentAttemptQuestion(Base):
    """
    Stores the exact questions assigned to an attempt.

    This ensures that refreshing an ongoing test does not
    generate a different question set.
    """

    __tablename__ = "assessment_attempt_questions"

    __table_args__ = (
        UniqueConstraint(
            "attempt_id",
            "question_id",
            name="uq_attempt_question"
        ),
        UniqueConstraint(
            "attempt_id",
            "question_order",
            name="uq_attempt_question_order"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    attempt_id = Column(
        Integer,
        ForeignKey("assessment_attempts.id"),
        nullable=False
    )

    question_id = Column(
        Integer,
        ForeignKey("assessment_questions.id"),
        nullable=False
    )

    question_order = Column(Integer, nullable=False)

    difficulty_at_assignment = Column(String(30), default="basic")

    # Stores randomized MCQ option order, e.g. ["C", "A", "D", "B"].
    option_order = Column(JSON, nullable=True)

    attempt = relationship(
        "AssessmentAttempt",
        back_populates="assigned_questions"
    )

    question = relationship(
        "AssessmentQuestion",
        back_populates="attempt_questions"
    )


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True, index=True)

    attempt_id = Column(
        Integer,
        ForeignKey("assessment_attempts.id"),
        nullable=False
    )

    question_id = Column(
        Integer,
        ForeignKey("assessment_questions.id"),
        nullable=False
    )

    # MCQ response
    selected_option = Column(String(1), nullable=True)

    # Coding response
    code_submission = Column(Text, nullable=True)

    # Evaluation results
    is_correct = Column(Boolean, default=False)
    evaluation_status = Column(String(30), default="not_evaluated")
    passed_tests = Column(Integer, default=0)
    total_tests = Column(Integer, default=0)
    execution_time_ms = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)

    submitted_at = Column(DateTime(timezone=True), server_default=func.now())

    attempt = relationship("AssessmentAttempt", back_populates="answers")
    question = relationship("AssessmentQuestion")

