
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Float,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    college_name = Column(String(200))
    department = Column(String(150))
    year_of_study = Column(Integer)
    graduation_year = Column(Integer)
    cgpa = Column(Float)

    preferred_role = Column(String(150))
    preferred_location = Column(String(150))
    bio = Column(Text)

    linkedin_url = Column(String(255))
    github_url = Column(String(255))
    portfolio_url = Column(String(255))
    resume_url = Column(String(255))

    profile_completion_percentage = Column(Integer, default=0)

    # Privacy fields
    profile_visibility = Column(
        String(40),
        default="visible_after_application_only",
    )
    allow_company_contact = Column(Boolean, default=False)
    allow_resume_view = Column(Boolean, default=True)
    allow_academic_details_view = Column(Boolean, default=True)
    consent_updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship(
        "User",
        back_populates="student_profile",
    )

    skills = relationship(
        "StudentSkill",
        back_populates="student",
        cascade="all, delete-orphan",
    )

    projects = relationship(
        "Project",
        back_populates="student",
        cascade="all, delete-orphan",
    )

    certificates = relationship(
        "Certificate",
        back_populates="student",
        cascade="all, delete-orphan",
    )

    applications = relationship(
        "Application",
        back_populates="student",
        cascade="all, delete-orphan",
    )

    recommendations = relationship(
        "Recommendation",
        back_populates="student",
        cascade="all, delete-orphan",
    )


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    company_name = Column(String(200), nullable=False)
    company_website = Column(String(255))
    company_description = Column(Text)
    industry = Column(String(150))
    company_size = Column(String(50))
    headquarters_location = Column(String(150))

    # Professional profile links
    linkedin_url = Column(String(255))
    github_url = Column(String(255))

    is_verified = Column(Boolean, default=False)
    logo_url = Column(String(255))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship(
        "User",
        back_populates="company_profile",
    )

    opportunities = relationship(
        "Opportunity",
        back_populates="company",
        cascade="all, delete-orphan",
    )


class FacultyProfile(Base):
    __tablename__ = "faculty_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    college_name = Column(String(200))
    department = Column(String(150))
    designation = Column(String(150))

    # Professional profile links
    linkedin_url = Column(String(255))
    github_url = Column(String(255))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    user = relationship(
        "User",
        back_populates="faculty_profile",
    )
