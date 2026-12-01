
from app.models.user import User

from app.models.profile import (
    StudentProfile,
    CompanyProfile,
    FacultyProfile,
)

from app.models.skill import (
    Skill,
    StudentSkill,
)

from app.models.project import Project
from app.models.certificate import Certificate

from app.models.opportunity import (
    Opportunity,
    OpportunitySkill,
)

from app.models.application import Application
from app.models.recommendation import Recommendation

from app.models.assessment import (
    Assessment,
    AssessmentQuestion,
    AssessmentAttempt,
    AssessmentAnswer,
    AssessmentAttemptQuestion,
)

from app.models.feedback import IndustryFeedback
from app.models.chat_message import ChatMessage
from app.models.email_verification import EmailVerification


__all__ = [
    "User",

    "StudentProfile",
    "CompanyProfile",
    "FacultyProfile",

    "Skill",
    "StudentSkill",

    "Project",
    "Certificate",

    "Opportunity",
    "OpportunitySkill",

    "Application",
    "Recommendation",

    "Assessment",
    "AssessmentQuestion",
    "AssessmentAttempt",
    "AssessmentAnswer",
    "AssessmentAttemptQuestion",

    "IndustryFeedback",
    "ChatMessage",
    "EmailVerification",
]
