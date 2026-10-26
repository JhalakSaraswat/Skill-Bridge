from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    opportunity_type = Column(String(30), default="internship")  # internship, full_time
    location = Column(String(150))
    work_mode = Column(String(30), default="onsite")  # remote, hybrid, onsite
    stipend_or_salary = Column(String(100))
    duration = Column(String(100))
    openings = Column(Integer, default=1)
    minimum_cgpa = Column(Float, nullable=True)
    allowed_departments = Column(String(300), nullable=True)
    deadline = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(20), default="active")  # draft, active, closed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("CompanyProfile", back_populates="opportunities")
    required_skills = relationship("OpportunitySkill", back_populates="opportunity", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="opportunity", cascade="all, delete-orphan")


class OpportunitySkill(Base):
    __tablename__ = "opportunity_skills"

    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    required_level = Column(Integer, default=1)  # 1-5
    importance_weight = Column(Integer, default=1)  # 1-5
    is_mandatory = Column(Boolean, default=False)

    opportunity = relationship("Opportunity", back_populates="required_skills")
    skill = relationship("Skill", back_populates="opportunity_skills")
