# ============================================================
# SKILLBRIDGE - ML FEATURE BUILDER
# ============================================================
#
# PURPOSE:
# This file converts raw SkillBridge database objects into
# structured numerical/categorical features that can be used
# by the Machine Learning models.
#
# DATA FLOW:
#
# Student Database
#       +
# Opportunity Database
#       +
# Application Database
#       ↓
# Feature Builder
#       ↓
# Pandas DataFrame
#       ↓
# ML Training / Prediction
#
# This file does NOT train any ML model.
#
# Its job is to answer:
#
# "What information about a student + opportunity should
#  we give to the ML model?"
#
# ============================================================


# ============================================================
# 1. IMPORT REQUIRED LIBRARIES
# ============================================================

# Regular expression library.
#
# Used to split project technology strings such as:
#
# "Python, FastAPI, SQL"
#
# into individual technologies.
import re


# Pandas is used to create the final ML training DataFrame.
import pandas as pd


# SQLAlchemy database session.
#
# Used when extracting application records from the database.
from sqlalchemy.orm import Session


# SkillBridge database models.
from app.models.application import Application
from app.models.skill import StudentSkill


# ============================================================
# 2. FINAL APPLICATION OUTCOMES
# ============================================================
#
# The ML classification model needs a binary target:
#
#     1 -> Positive outcome
#     0 -> Negative outcome
#
# We only convert FINAL application statuses into labels.
#
# For example:
#
# selected              -> 1
# internship_completed  -> 1
# rejected              -> 0
#
# Pending/intermediate statuses are NOT automatically treated
# as success or failure.
#
# This is important because:
#
#     pending != rejected
#
# and
#
#     pending != selected
#
# ============================================================

FINAL_OUTCOMES = {

    # Positive outcomes
    "selected": 1,
    "internship_completed": 1,

    # Negative outcome
    "rejected": 0,
}


# ============================================================
# 3. TEXT NORMALIZATION
# ============================================================

def normalize_text(value):
    """
    Normalize text so that comparisons are consistent.

    Example:

        " Python "
            ↓
        "python"

        "SQL"
            ↓
        "sql"

    This is important for skill matching because:

        "Python"
        "python"
        " PYTHON "

    should be treated as the same skill.
    """

    # If value is None/empty, return an empty string.
    if not value:
        return ""

    # Convert to string, remove extra spaces,
    # and convert to lowercase.
    return str(value).strip().lower()


# ============================================================
# 4. EXTRACT TECHNOLOGIES FROM PROJECTS
# ============================================================

def extract_technologies(projects):
    """
    Extract unique technologies mentioned in
    student projects.

    Example project technology field:

        "Python, FastAPI, SQL"

    becomes:

        {
            "python",
            "fastapi",
            "sql"
        }

    The function returns a SET so duplicate technologies
    are counted only once.
    """

    # Set automatically removes duplicates.
    technologies = set()


    # Process every student project.
    for project in projects:

        # Check whether the project has technologies listed.
        if project.technologies:

            # Split technology strings using:
            #
            # comma ,
            # semicolon ;
            # slash /
            # pipe |
            #
            # Example:
            #
            # "Python, FastAPI/SQL"
            #
            # becomes separate items.
            items = re.split(
                r"[,;/|]",
                project.technologies
            )


            # Process every extracted technology.
            for item in items:

                # Normalize the technology name.
                item = normalize_text(
                    item
                )


                # Ignore empty values.
                if item:

                    # Add technology to unique set.
                    technologies.add(
                        item
                    )


    # Return unique technologies.
    return technologies


# ============================================================
# 5. BUILD STUDENT FEATURES
# ============================================================
#
# This function converts the student's profile into
# ML-friendly features.
#
# Example:
#
# Student:
#     CGPA = 8.5
#     Skills = Python, SQL, FastAPI
#     Projects = 3
#     Verified Skills = 2
#
# becomes approximately:
#
#     cgpa = 8.5
#     student_skill_count = 3
#     verified_skill_count = 2
#     project_count = 3
#     ...
#
# ============================================================

def build_student_features(student):
    """
    Extract student profile, skills and project features.
    """

    # --------------------------------------------------------
    # Get student's skills.
    # --------------------------------------------------------
    #
    # If skills are unavailable, use an empty list.
    student_skills = student.skills or []


    # --------------------------------------------------------
    # Get student's projects.
    # --------------------------------------------------------
    #
    # If projects are unavailable, use an empty list.
    projects = student.projects or []


    # --------------------------------------------------------
    # Temporary collections
    # --------------------------------------------------------

    # Stores unique normalized skill names.
    #
    # Example:
    # {"python", "sql", "java"}
    skill_names = set()


    # Stores proficiency values.
    #
    # Example:
    # [4, 3, 5]
    proficiency_values = []

    # Assessment-derived evidence from the existing assessment engine.
    assessment_scores_by_skill = {}
    assessment_score_values = []
    assessment_scored_count = 0
    weak_assessment_skill_count = 0
    strong_assessment_skill_count = 0


    # Counts how many skills have been verified.
    verified_count = 0


    # ========================================================
    # PROCESS STUDENT SKILLS
    # ========================================================

    for item in student_skills:

        # Check whether the StudentSkill record
        # is connected to an actual Skill.
        if item.skill:

            # Store normalized skill name.
            skill_names.add(
                normalize_text(
                    item.skill.name
                )
            )


        # Store proficiency level.
        #
        # If proficiency is missing, use 0.
        proficiency_values.append(
            item.proficiency_level or 0
        )

        # Assessment-derived evidence.
        # This value is populated by the existing assessment engine.
        assessment_score = item.assessment_score

        if (
            item.skill
            and assessment_score is not None
        ):
            normalized_skill = normalize_text(
                item.skill.name
            )
            score = float(assessment_score)

            assessment_scores_by_skill[
                normalized_skill
            ] = score

            assessment_score_values.append(score)
            assessment_scored_count += 1

            if score < 60:
                weak_assessment_skill_count += 1

            if score >= 75:
                strong_assessment_skill_count += 1


        # Count verified skills.
        if item.is_verified:
            verified_count += 1


    # ========================================================
    # EXTRACT PROJECT TECHNOLOGIES
    # ========================================================

    technologies = extract_technologies(
        projects
    )


    # ========================================================
    # CALCULATE AVERAGE SKILL PROFICIENCY
    # ========================================================
    #
    # Example:
    #
    # Python = 4
    # SQL    = 3
    # Java   = 5
    #
    # Average:
    #
    # (4 + 3 + 5) / 3 = 4
    #
    # If the student has no skills:
    #
    # average proficiency = 0
    # ========================================================

    average_proficiency = (

        sum(
            proficiency_values
        )
        /
        len(
            proficiency_values
        )

        if proficiency_values
        else 0
    )


    # ========================================================
    # RETURN STUDENT FEATURES
    # ========================================================
    #
    # These values will later become columns in the
    # ML training dataset.
    #
    # "_skill_names" is an internal helper field.
    # It is used later for skill matching and removed before
    # sending the final row to the ML model.
    # ========================================================

    return {

        # Academic performance.
        "cgpa":
            student.cgpa or 0,

        # Indicates whether CGPA was originally missing.
        #
        # 1 -> CGPA missing
        # 0 -> CGPA available
        "cgpa_missing":
            int(
                student.cgpa is None
            ),


        # Academic year.
        "year_of_study":
            student.year_of_study or 0,


        # Expected graduation year.
        "graduation_year":
            student.graduation_year or 0,


        # Percentage of profile completed.
        "profile_completion":
            (
                student.profile_completion_percentage
                or 0
            ),


        # Number of skills listed by the student.
        "student_skill_count":
            len(
                student_skills
            ),


        # Number of verified skills.
        "verified_skill_count":
            verified_count,


        # Average proficiency across skills.
        "average_proficiency":
            average_proficiency,


        # Number of skills with assessment evidence.
        "assessment_scored_skill_count":
            assessment_scored_count,

        # Average demonstrated assessment performance.
        "average_assessment_score":
            (
                sum(assessment_score_values)
                /
                len(assessment_score_values)
                if assessment_score_values
                else 0
            ),

        # Assessed skills below 60%.
        "weak_assessment_skill_count":
            weak_assessment_skill_count,

        # Assessed skills at or above 75%.
        "strong_assessment_skill_count":
            strong_assessment_skill_count,

        # Explicit indicator for assessment-history availability.
        "has_assessment_evidence":
            int(assessment_scored_count > 0),

        # Internal mapping for opportunity-specific assessment matching.
        "_assessment_scores_by_skill":
            assessment_scores_by_skill,


        # Number of projects.
        "project_count":
            len(
                projects
            ),


        # Number of unique technologies
        # mentioned in projects.
        "technology_count":
            len(
                technologies
            ),


        # Student's department.
        "department":
            normalize_text(
                student.department
            ),


        # Student's preferred career role.
        "preferred_role":
            normalize_text(
                student.preferred_role
            ),


        # Student's preferred location.
        "preferred_location":
            normalize_text(
                student.preferred_location
            ),


        # Internal skill set used for matching.
        "_skill_names":
            skill_names,
    }


# ============================================================
# 6. BUILD OPPORTUNITY FEATURES
# ============================================================
#
# This function determines how well a student's profile
# matches a particular opportunity.
#
# Example:
#
# Student skills:
#     Python
#     SQL
#
# Opportunity requires:
#     Python
#     SQL
#     React
#
# Result:
#
#     matched skills = 2
#     missing skills = 1
#     skill coverage = 2/3
#
# These values become ML features.
#
# ============================================================

def build_opportunity_features(
    opportunity,
    student_features
):
    """
    Calculate how well a student's skills match an opportunity.
    """

    # --------------------------------------------------------
    # Get required skills for the opportunity.
    # --------------------------------------------------------

    required_skills = (
        opportunity.required_skills
        or []
    )


    # --------------------------------------------------------
    # Get student's normalized skill names.
    # --------------------------------------------------------

    student_skill_names = (
        student_features[
            "_skill_names"
        ]
    )


    # --------------------------------------------------------
    # Initialize matching counters.
    # --------------------------------------------------------

    # Number of required skills matched.
    matched_count = 0


    # Total number of mandatory skills.
    mandatory_count = 0


    # Number of mandatory skills matched.
    mandatory_matched = 0


    # Total importance weight of all skills.
    total_weight = 0


    # Importance weight of matched skills.
    matched_weight = 0


    # Skills missing from student's profile.
    skill_gaps = []

    # Required skills with weak assessment evidence.
    assessment_skill_gaps = []

    assessment_scores_by_skill = student_features.get(
        "_assessment_scores_by_skill",
        {},
    )

    assessment_match_values = []
    assessment_weight_total = 0.0
    assessment_weighted_match_total = 0.0


    # ========================================================
    # PROCESS EVERY REQUIRED SKILL
    # ========================================================

    for requirement in required_skills:

        # Ignore malformed requirement records.
        if not requirement.skill:
            continue


        # Normalize required skill name.
        skill_name = normalize_text(
            requirement.skill.name
        )


        # ----------------------------------------------------
        # Importance weight
        # ----------------------------------------------------
        #
        # A skill can have a larger importance weight.
        #
        # Example:
        #
        # Python -> weight 5
        # Git    -> weight 1
        #
        # Missing Python should therefore affect
        # weighted matching more strongly.
        # ----------------------------------------------------

        weight = max(
            1,
            requirement.importance_weight or 1
        )


        # Add weight to total opportunity skill weight.
        total_weight += weight


        # ----------------------------------------------------
        # Check whether skill is mandatory.
        # ----------------------------------------------------

        if requirement.is_mandatory:

            mandatory_count += 1


        # ====================================================
        # CHECK STUDENT SKILL MATCH
        # ====================================================

        if skill_name in student_skill_names:

            # Student has this required skill.
            matched_count += 1


            # Add its importance weight.
            matched_weight += weight


            # If mandatory, count it as mandatory matched.
            if requirement.is_mandatory:
                mandatory_matched += 1

        else:

            # Student does not have the skill.
            #
            # Store it as a skill gap.
            skill_gaps.append(
                skill_name
            )

        # Assessment-aware evidence for this required skill.
        assessment_score = assessment_scores_by_skill.get(
            skill_name
        )

        if assessment_score is not None:
            assessment_match_values.append(
                assessment_score
            )

            assessment_weight_total += weight

            assessment_weighted_match_total += (
                (assessment_score / 100.0)
                * weight
            )

            # Demonstrated performance is weak even though the
            # student has assessment evidence for this skill.
            if assessment_score < 60:
                assessment_skill_gaps.append(
                    skill_name
                )


    # ========================================================
    # COUNT VALID REQUIRED SKILLS
    # ========================================================

    required_count = len([
        item

        for item in required_skills

        if item.skill
    ])


    # ========================================================
    # SKILL COVERAGE
    # ========================================================
    #
    # Formula:
    #
    # matched skills / required skills
    #
    # Example:
    #
    # 3 matched / 4 required = 0.75
    #
    # ========================================================

    skill_coverage = (

        matched_count
        /
        required_count

        if required_count
        else 0
    )


    # ========================================================
    # WEIGHTED SKILL MATCH
    # ========================================================
    #
    # Formula:
    #
    # matched importance weight
    # -------------------------
    # total importance weight
    #
    # This gives more importance to critical skills.
    # ========================================================

    weighted_skill_match = (

        matched_weight
        /
        total_weight

        if total_weight
        else 0
    )


    # ========================================================
    # MANDATORY SKILL COVERAGE
    # ========================================================
    #
    # Formula:
    #
    # matched mandatory skills
    # ------------------------
    # total mandatory skills
    #
    # If there are no mandatory skills, we use 1.
    # ========================================================

    mandatory_coverage = (

        mandatory_matched
        /
        mandatory_count

        if mandatory_count
        else 1
    )


    # ========================================================
    # DEPARTMENT MATCH
    # ========================================================

    # Get student's department.
    student_department = (
        student_features[
            "department"
        ]
    )


    # --------------------------------------------------------
    # Opportunity may specify allowed departments
    # as a comma-separated string.
    #
    # Example:
    #
    # "CSE, IT, ECE"
    #
    # --------------------------------------------------------

    allowed_departments = [

        normalize_text(
            item
        )

        for item in (
            opportunity.allowed_departments
            or ""
        ).split(",")

        if item.strip()
    ]


    # --------------------------------------------------------
    # Department is considered a match when:
    #
    # 1. Student department is explicitly allowed
    #
    # OR
    #
    # 2. Opportunity has no department restriction.
    # --------------------------------------------------------

    department_match = int(

        student_department
        in allowed_departments

        or

        not allowed_departments
    )


    # ========================================================
    # COMPANY INFORMATION
    # ========================================================

    # Get company linked to the opportunity.
    #
    # Some opportunities may not have a company object,
    # so we safely handle that case.
    company = opportunity.company


    # ========================================================
    # RETURN OPPORTUNITY FEATURES
    # ========================================================

    return {

        # Minimum CGPA required by opportunity.
        "minimum_cgpa":
            opportunity.minimum_cgpa or 0,


        # ----------------------------------------------------
        # CGPA eligibility
        # ----------------------------------------------------
        #
        # 1 -> Student satisfies CGPA requirement
        # 0 -> Student does not satisfy requirement
        #
        # If no minimum CGPA is specified,
        # student is considered eligible.
        # ----------------------------------------------------

        "cgpa_eligible": int(

            opportunity.minimum_cgpa is None

            or

            student_features[
                "cgpa"
            ]
            >=
            opportunity.minimum_cgpa
        ),


        # Department compatibility.
        "department_match":
            department_match,


        # Number of required skills.
        "required_skill_count":
            required_count,


        # Number of required skills student possesses.
        "matched_skill_count":
            matched_count,


        # Number of missing skills.
        "missing_skill_count":
            len(
                skill_gaps
            ),


        # Basic percentage of skills matched.
        "skill_coverage":
            skill_coverage,


        # Importance-weighted skill match.
        "weighted_skill_match":
            weighted_skill_match,


        # Mandatory skill coverage.
        "mandatory_coverage":
            mandatory_coverage,


        # Total mandatory skills.
        "mandatory_skill_count":
            mandatory_count,


        # Number of required skills with assessment evidence.
        "assessment_matched_skill_count":
            len(assessment_match_values),

        # Number of required skills with weak assessment evidence.
        "assessment_gap_count":
            len(assessment_skill_gaps),

        # Average assessment score across required skills that
        # actually have assessment evidence.
        "assessment_skill_match":
            (
                sum(assessment_match_values)
                /
                len(assessment_match_values)
                if assessment_match_values
                else 0
            ),

        # Importance-weighted assessment score.
        "assessment_weighted_skill_match":
            (
                assessment_weighted_match_total
                /
                assessment_weight_total
                if assessment_weight_total
                else 0
            ),

        # Explicitly tells the model whether assessment evidence
        # exists for at least one required skill.
        "has_assessment_skill_evidence":
            int(
                len(assessment_match_values) > 0
            ),

        # Human-readable assessment-specific gaps.
        "_assessment_skill_gaps":
            assessment_skill_gaps,


        # Opportunity type.
        #
        # Example:
        # internship
        # job
        # training
        "opportunity_type":
            normalize_text(
                opportunity.opportunity_type
            ),


        # Work mode.
        #
        # Example:
        # remote
        # hybrid
        # onsite
        "work_mode":
            normalize_text(
                opportunity.work_mode
            ),


        # Company industry.
        "industry":
            normalize_text(
                company.industry
                if company
                else ""
            ),


        # Opportunity title is used as the opportunity role.
        "opportunity_role":
            normalize_text(
                opportunity.title
            ),


        # Internal skill-gap list.
        #
        # This is useful for recommendations but is removed
        # before the final ML feature row is created.
        "_skill_gaps":
            skill_gaps,
    }


# ============================================================
# 7. BUILD ONE APPLICATION'S ML FEATURES
# ============================================================
#
# This function combines:
#
#     Student features
#           +
#     Opportunity features
#           +
#     Application information
#
# into ONE row of the ML dataset.
#
# Example:
#
# Student A applied to Opportunity X
#
#                ↓
#
# One complete feature row
#
# ============================================================

def build_application_features(
    application
):
    """
    Build one ML dataset row from one application.
    """

    # --------------------------------------------------------
    # Get related student and opportunity.
    # --------------------------------------------------------

    student = (
        application.student
    )

    opportunity = (
        application.opportunity
    )


    # --------------------------------------------------------
    # Build student-level features.
    # --------------------------------------------------------

    student_features = (
        build_student_features(
            student
        )
    )


    # --------------------------------------------------------
    # Build opportunity-specific matching features.
    # --------------------------------------------------------

    opportunity_features = (
        build_opportunity_features(
            opportunity,
            student_features
        )
    )


    # --------------------------------------------------------
    # Extract internal skill gaps.
    #
    # They are useful for recommendations but are not directly
    # passed as a raw list into the ML model.
    # --------------------------------------------------------

    skill_gaps = (
        opportunity_features.pop(
            "_skill_gaps"
        )
    )

    assessment_skill_gaps = (
        opportunity_features.pop(
            "_assessment_skill_gaps"
        )
    )


    # Remove internal skill set.
    #
    # ML model uses numeric/categorical features instead.
    student_features.pop(
        "_skill_names",
        None
    )

    student_features.pop(
        "_assessment_scores_by_skill",
        None
    )


    # ========================================================
    # CREATE FINAL ROW
    # ========================================================

    row = {

        # Add all student features.
        **student_features,


        # Add all opportunity matching features.
        **opportunity_features,


        # ----------------------------------------------------
        # Application identifiers
        # ----------------------------------------------------
        #
        # These are useful for tracking and recommendations.
        # They are NOT included in the model feature lists.
        # ----------------------------------------------------

        "application_id":
            application.id,

        "student_id":
            application.student_id,

        "opportunity_id":
            application.opportunity_id,


        # ----------------------------------------------------
        # Existing match score
        # ----------------------------------------------------
        #
        # If unavailable, use 0.
        # ----------------------------------------------------

        "match_score": (

            application.match_score

            if application.match_score is not None

            else 0
        ),


        # Current application status.
        "status":
            normalize_text(
                application.status
            ),


        # Skills missing for this opportunity.
        "skill_gaps":
            skill_gaps,

        "assessment_skill_gaps":
            assessment_skill_gaps,
    }


    # ========================================================
    # CREATE BINARY OUTCOME LABEL
    # ========================================================
    #
    # Only final statuses receive a classification label.
    #
    # selected              -> 1
    # internship_completed  -> 1
    # rejected              -> 0
    #
    # Anything else:
    #
    # pending
    # applied
    # shortlisted
    # interview
    #
    # remains None.
    #
    # This prevents incorrect labels from entering
    # supervised ML training.
    # ========================================================

    row[
        "outcome_label"
    ] = FINAL_OUTCOMES.get(
        row["status"],
        None
    )


    # Return complete application feature row.
    return row


# ============================================================
# 8. BUILD TRAINING DATAFRAME
# ============================================================
#
# This is the main function used to convert database
# application history into a Pandas DataFrame.
#
# DATABASE:
#
# Applications
#      ↓
# Student + Opportunity
#      ↓
# Feature Builder
#      ↓
# Pandas DataFrame
#      ↓
# train_models.py
#
# ============================================================

def build_training_dataframe(
    db: Session
):
    """
    Extract historical application data and convert it
    into a Pandas DataFrame.

    Returns an empty DataFrame if no applications exist.
    """

    # --------------------------------------------------------
    # Fetch all application records from database.
    # --------------------------------------------------------

    applications = (
        db.query(
            Application
        ).all()
    )


    # List that will contain one dictionary per application.
    rows = []


    # ========================================================
    # PROCESS APPLICATIONS
    # ========================================================

    for application in applications:

        # ----------------------------------------------------
        # Ignore incomplete application relationships.
        #
        # ML training requires both:
        #
        #     Student
        #     Opportunity
        #
        # ----------------------------------------------------

        if (
            not application.student
            or
            not application.opportunity
        ):
            continue


        # ----------------------------------------------------
        # Convert this application into one feature row.
        # ----------------------------------------------------

        rows.append(
            build_application_features(
                application
            )
        )


    # ========================================================
    # CONVERT TO PANDAS DATAFRAME
    # ========================================================
    #
    # Each application becomes one row.
    #
    # Each feature becomes one column.
    #
    # Example:
    #
    # | cgpa | skill_coverage | project_count | outcome |
    # |------|----------------|----------------|---------|
    # | 8.5  | 0.80           | 3              | 1       |
    # | 6.8  | 0.40           | 1              | 0       |
    #
    # ========================================================

    return pd.DataFrame(
        rows
    )


# ============================================================
# 9. BUILD PREDICTION-TIME FEATURES
# ============================================================
#
# This function is used when we want to predict a match
# BEFORE an application exists.
#
# Example:
#
# New Student
#      +
# Internship Opportunity
#      ↓
# get_student_opportunity_features()
#      ↓
# ML Model
#      ↓
# Prediction
#
# This is different from build_training_dataframe()
# because there may be no Application record yet.
#
# ============================================================

def get_student_opportunity_features(
    student,
    opportunity
):
    """
    Build features for a new student-opportunity match.

    Used during prediction when no application exists yet.
    """

    # --------------------------------------------------------
    # Build student profile features.
    # --------------------------------------------------------

    student_features = (
        build_student_features(
            student
        )
    )


    # --------------------------------------------------------
    # Calculate how well this student's skills match
    # the selected opportunity.
    # --------------------------------------------------------

    opportunity_features = (
        build_opportunity_features(
            opportunity,
            student_features
        )
    )


    # --------------------------------------------------------
    # Extract skill gaps.
    #
    # These can be displayed to the student/company as:
    #
    # "Missing skills: React, Docker"
    # --------------------------------------------------------

    skill_gaps = (
        opportunity_features.pop(
            "_skill_gaps"
        )
    )

    assessment_skill_gaps = (
        opportunity_features.pop(
            "_assessment_skill_gaps"
        )
    )


    # --------------------------------------------------------
    # Remove internal skill-name set.
    #
    # It is not a model feature.
    # --------------------------------------------------------

    student_features.pop(
        "_skill_names",
        None
    )

    student_features.pop(
        "_assessment_scores_by_skill",
        None
    )


    # ========================================================
    # RETURN PREDICTION FEATURES
    # ========================================================

    return {

        # Student features.
        **student_features,

        # Opportunity matching features.
        **opportunity_features,

        # Human-readable missing skill information.
        "skill_gaps":
            skill_gaps,

        # Required skills with weak assessment evidence.
        "assessment_skill_gaps":
            assessment_skill_gaps,
    }