"""Privacy-aware filtering of student data shown to companies.

Central place that enforces the student's consent choices. Used by the
candidate-detail endpoint and the applicants list so a company only ever
receives fields the student has consented to share.
"""
from typing import Dict, Optional
from app.models.profile import StudentProfile
from app.models.application import Application


def build_candidate_view(student: StudentProfile, application: Optional[Application], company_id: int) -> Dict:
    """Build a company-facing view of a student's profile respecting privacy.

    Rules:
    - Companies can only see any detail at all if the student is not
      'private', OR the student has applied to one of this company's
      opportunities (application is not None and belongs to this company).
    - Resume, academic details, and contact are gated by their own toggles.
    """
    has_applied_to_this_company = (
        application is not None and application.opportunity.company_id == company_id
    )

    can_view_at_all = (
        student.profile_visibility != "private" or has_applied_to_this_company
    )

    if not can_view_at_all:
        return {
            "id": student.id,
            "visible": False,
            "message": "This candidate has not made their profile visible to your company.",
        }

    view = {
        "id": student.id,
        "visible": True,
        "full_name": student.user.full_name if student.user else None,
        "preferred_role": student.preferred_role,
        "bio": student.bio,
        "college_name": student.college_name if (
            student.allow_academic_details_view or has_applied_to_this_company
        ) else None,
    }

    if student.allow_academic_details_view:
        view.update({
            "department": student.department,
            "year_of_study": student.year_of_study,
            "graduation_year": student.graduation_year,
            "cgpa": student.cgpa,
        })
    else:
        view.update({
            "department": None, "year_of_study": None,
            "graduation_year": None, "cgpa": None,
            "academic_details_hidden": True,
        })

    if student.allow_resume_view:
        view["resume_url"] = student.resume_url
    else:
        view["resume_url"] = None
        view["resume_hidden"] = True

    view["portfolio_url"] = student.portfolio_url
    view["github_url"] = student.github_url
    view["linkedin_url"] = student.linkedin_url

    if student.allow_company_contact and student.user:
        view["contact_email"] = student.user.email
    else:
        view["contact_email"] = None
        view["contact_hidden"] = True

    return view
