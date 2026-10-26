from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    resource_type = Column(String(30), default="course")  # course, project, assessment, workshop
    resource_url = Column(String(255), nullable=True)
    priority = Column(String(20), default="medium")  # high, medium, low
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    student = relationship("StudentProfile", back_populates="recommendations")
    skill = relationship("Skill")
