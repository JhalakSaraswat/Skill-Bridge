from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class IndustryFeedback(Base):
    __tablename__ = "industry_feedback"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), unique=True, nullable=False)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id"), nullable=False)
    feedback_stage = Column(String(30), default="interview")  # interview, internship_completion, final_selection
    technical_skills_rating = Column(Integer, default=3)
    communication_rating = Column(Integer, default=3)
    problem_solving_rating = Column(Integer, default=3)
    teamwork_rating = Column(Integer, default=3)
    professionalism_rating = Column(Integer, default=3)
    strengths = Column(Text)
    improvement_areas = Column(Text)
    recommended_skills = Column(Text)
    comments = Column(Text)
    is_visible_to_student = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    application = relationship("Application", back_populates="feedback")
    company = relationship("CompanyProfile")
    student = relationship("StudentProfile")
    opportunity = relationship("Opportunity")
