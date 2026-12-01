# ============================================================
# SKILLBRIDGE - SYNTHETIC DEMO DATASET GENERATOR
# ============================================================
#
# PURPOSE:
# This file generates synthetic/representative data for
# demonstrating and testing the SkillBridge ML pipeline.
#
# IMPORTANT:
# ------------------------------------------------------------
# This is NOT real SkillBridge student data.
# This is NOT actual internship/company selection data.
# This data must never be presented as real historical data.
#
# WHY DO WE NEED THIS?
# ------------------------------------------------------------
# In the early stage of SkillBridge, there may not be enough
# real historical application records to train ML models.
#
# Therefore:
#
#     Synthetic Demo Data
#             ↓
#     Train/Test ML Pipeline
#             ↓
#     Demonstrate Six Models
#
# Later, when enough real platform data becomes available:
#
#     Real SkillBridge Data
#             ↓
#     Data Validation
#             ↓
#     Eligibility Check
#             ↓
#     Real Model Training
#
# The real-data training logic is handled separately in
# train_models.py.
#
# SIX ML MODELS THAT USE THIS DATA:
#
# 1. Linear Regression
# 2. Logistic Regression
# 3. KNN
# 4. Decision Tree
# 5. Random Forest
# 6. K-Means
#
# ============================================================


# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

# NumPy is used for:
# - random number generation
# - numerical calculations
# - clipping values
# - generating controlled noise
import numpy as np


# Pandas is used to create the final DataFrame.
import pandas as pd


# ============================================================
# 2. RANDOM STATE
# ============================================================
#
# A fixed random seed makes the synthetic dataset reproducible.
#
# Example:
#
# If we run the program today and again tomorrow,
# the same random seed will produce the same dataset.
#
# This is useful for:
# - debugging
# - ML experiments
# - comparing model results
# - viva/demo consistency
#
# ============================================================

RANDOM_STATE = 42


# ============================================================
# 3. GENERATE SYNTHETIC DATASET
# ============================================================

def generate_demo_dataset(
    number_of_students=150,
    opportunities_per_student=4,
):
    """
    Generate a synthetic dataset for demonstrating
    the six SkillBridge ML algorithms.

    Parameters
    ----------
    number_of_students : int
        Number of synthetic students to generate.

    opportunities_per_student : int
        Number of synthetic opportunity records generated
        for every student.

    Returns
    -------
    pandas.DataFrame
        Synthetic ML-ready dataset.

    IMPORTANT
    ---------
    This dataset is only for demonstration/testing.
    It must never be represented as real SkillBridge
    student or internship selection data.
    """

    # ========================================================
    # 4. RANDOM NUMBER GENERATOR
    # ========================================================
    #
    # We use NumPy's modern random generator.
    #
    # Using RANDOM_STATE = 42 ensures reproducibility.
    #
    # ========================================================

    rng = np.random.default_rng(
        RANDOM_STATE
    )


    # ========================================================
    # 5. SYNTHETIC CATEGORICAL VALUES
    # ========================================================
    #
    # These values represent possible categories that can
    # exist in SkillBridge.
    #
    # They are representative/demo values, NOT extracted
    # from real student records.
    # ========================================================

    departments = [
        "computer science",
        "information technology",
        "electronics",
        "mechanical",
        "electrical",
    ]


    roles = [
        "python developer",
        "data analyst",
        "machine learning engineer",
        "frontend developer",
        "cloud engineer",
    ]


    locations = [
        "delhi",
        "bangalore",
        "mumbai",
        "hyderabad",
        "remote",
    ]


    opportunity_types = [
        "internship",
        "full_time",
    ]


    work_modes = [
        "remote",
        "hybrid",
        "onsite",
    ]


    industries = [
        "technology",
        "finance",
        "healthcare",
        "education",
        "e-commerce",
    ]


    # ========================================================
    # 6. DATA ROW STORAGE
    # ========================================================
    #
    # Every dictionary added to this list becomes one row
    # in the final Pandas DataFrame.
    #
    # Because every student gets multiple opportunities:
    #
    #     150 students × 4 opportunities
    #
    # gives:
    #
    #     600 application-like records.
    #
    # ========================================================

    rows = []


    # ========================================================
    # 7. GENERATE STUDENT-LEVEL INFORMATION
    # ========================================================
    #
    # These features remain consistent for all opportunities
    # belonging to the same synthetic student.
    #
    # This is important because the real SkillBridge dataset
    # also has multiple opportunities/applications associated
    # with the same student.
    #
    # ========================================================

    for student_id in range(
        1,
        number_of_students + 1
    ):

        # ----------------------------------------------------
        # CGPA
        # ----------------------------------------------------
        #
        # Generate CGPA between 5.5 and 10.0.
        #
        # Example:
        # 7.82
        # 8.91
        # 6.45
        #
        # ----------------------------------------------------

        cgpa = round(
            float(
                rng.uniform(
                    5.5,
                    10.0
                )
            ),
            2
        )


        # ----------------------------------------------------
        # YEAR OF STUDY
        # ----------------------------------------------------
        #
        # Generates a year from 1 to 4.
        # ----------------------------------------------------

        year = int(
            rng.integers(
                1,
                5
            )
        )


        # ----------------------------------------------------
        # PROFILE COMPLETION
        # ----------------------------------------------------
        #
        # Percentage from 30% to 100%.
        # ----------------------------------------------------

        profile_completion = int(
            rng.integers(
                30,
                101
            )
        )


        # ----------------------------------------------------
        # TOTAL STUDENT SKILLS
        # ----------------------------------------------------
        #
        # Represents how many skills the student has listed.
        #
        # Range:
        # 2 to 15
        #
        # ----------------------------------------------------

        skill_count = int(
            rng.integers(
                2,
                16
            )
        )


        # ----------------------------------------------------
        # VERIFIED SKILLS
        # ----------------------------------------------------
        #
        # Verified skills cannot be greater than total skills.
        #
        # Therefore:
        #
        #     0 <= verified_count <= skill_count
        #
        # ----------------------------------------------------

        verified_count = int(
            rng.integers(
                0,
                skill_count + 1
            )
        )


        # ----------------------------------------------------
        # AVERAGE PROFICIENCY
        # ----------------------------------------------------
        #
        # Skill proficiency is represented on approximately
        # a 1-5 scale.
        #
        # 1 -> Beginner
        # 3 -> Intermediate
        # 5 -> Advanced
        #
        # ----------------------------------------------------

        average_proficiency = round(
            float(
                rng.uniform(
                    1.0,
                    5.0
                )
            ),
            2
        )


        # ----------------------------------------------------
        # PROJECT COUNT
        # ----------------------------------------------------
        #
        # Number of projects:
        #
        # 0 to 8
        #
        # ----------------------------------------------------

        project_count = int(
            rng.integers(
                0,
                9
            )
        )


        # ----------------------------------------------------
        # TECHNOLOGY COUNT
        # ----------------------------------------------------
        #
        # Number of unique technologies used in projects.
        #
        # ----------------------------------------------------

        technology_count = int(
            rng.integers(
                1,
                13
            )
        )


        # ----------------------------------------------------
        # STUDENT DEPARTMENT
        # ----------------------------------------------------

        department = str(
            rng.choice(
                departments
            )
        )


        # ----------------------------------------------------
        # PREFERRED CAREER ROLE
        # ----------------------------------------------------

        preferred_role = str(
            rng.choice(
                roles
            )
        )


        # ----------------------------------------------------
        # PREFERRED LOCATION
        # ----------------------------------------------------

        preferred_location = str(
            rng.choice(
                locations
            )
        )


        # ====================================================
        # 8. GENERATE MULTIPLE OPPORTUNITIES
        # ====================================================
        #
        # Every student gets multiple synthetic opportunity
        # records.
        #
        # This creates a more realistic ML structure:
        #
        # Student 1
        #    ├── Opportunity 1
        #    ├── Opportunity 2
        #    ├── Opportunity 3
        #    └── Opportunity 4
        #
        # Student 2
        #    ├── Opportunity 1
        #    ├── Opportunity 2
        #    ├── Opportunity 3
        #    └── Opportunity 4
        #
        # ...
        #
        # ====================================================

        for opportunity_index in range(
            opportunities_per_student
        ):

            # =================================================
            # 9. OPPORTUNITY REQUIRED SKILLS
            # =================================================
            #
            # Number of skills required by this opportunity.
            #
            # Example:
            #
            # Python Developer:
            #     Python
            #     SQL
            #     Git
            #     REST API
            #
            # =================================================

            required_count = int(
                rng.integers(
                    2,
                    9
                )
            )


            # =================================================
            # 10. MATCHED SKILLS
            # =================================================
            #
            # The old version generated matched skills
            # independently:
            #
            #     matched_count = random
            #
            # That could produce logically weak synthetic data.
            #
            # Here we constrain matching using the student's
            # available skill count.
            #
            # The student cannot realistically match more
            # required skills than they have skills available.
            #
            # =================================================

            maximum_possible_match = min(
                required_count,
                skill_count
            )


            # Generate number of matched skills.
            matched_count = int(
                rng.integers(
                    0,
                    maximum_possible_match + 1
                )
            )


            # -------------------------------------------------
            # Missing skills
            # -------------------------------------------------
            #
            # Required skills - matched skills
            #
            # This guarantees:
            #
            # matched + missing = required
            #
            # -------------------------------------------------

            missing_count = (
                required_count
                - matched_count
            )


            # =================================================
            # 11. MANDATORY SKILLS
            # =================================================
            #
            # Some required skills are mandatory.
            #
            # Mandatory count cannot exceed required count.
            # =================================================

            mandatory_count = int(
                rng.integers(
                    1,
                    required_count + 1
                )
            )


            # =================================================
            # 12. MANDATORY SKILLS MATCHED
            # =================================================
            #
            # IMPORTANT FIX:
            #
            # Previously, mandatory_matched could become larger
            # than matched_count.
            #
            # Example of the old impossible situation:
            #
            # matched_count = 2
            # mandatory_count = 3
            # mandatory_matched = 3
            #
            # A student cannot match 3 mandatory skills if
            # they only matched 2 skills overall.
            #
            # Therefore:
            #
            # mandatory_matched <= matched_count
            # mandatory_matched <= mandatory_count
            #
            # =================================================

            maximum_mandatory_match = min(
                mandatory_count,
                matched_count
            )


            mandatory_matched = int(
                rng.integers(
                    0,
                    maximum_mandatory_match + 1
                )
            )


            # =================================================
            # 13. BASIC SKILL COVERAGE
            # =================================================
            #
            # Formula:
            #
            #     matched skills
            #     ----------------
            #     required skills
            #
            # Example:
            #
            # 4 matched / 5 required
            # = 0.80
            #
            # =================================================

            skill_coverage = (
                matched_count
                /
                required_count
            )


            # =================================================
            # 14. MANDATORY SKILL COVERAGE
            # =================================================
            #
            # Formula:
            #
            #     matched mandatory skills
            #     ------------------------
            #     total mandatory skills
            #
            # =================================================

            mandatory_coverage = (
                mandatory_matched
                /
                mandatory_count
            )


            # =================================================
            # 15. WEIGHTED SKILL MATCH
            # =================================================
            #
            # Not all skills have equal importance.
            #
            # The weighted score is based on basic skill
            # coverage plus controlled noise.
            #
            # np.clip ensures the result stays between:
            #
            #     0 and 1
            #
            # =================================================

            weighted_skill_match = float(
                np.clip(
                    skill_coverage
                    +
                    rng.normal(
                        0,
                        0.10
                    ),
                    0,
                    1,
                )
            )


            # =================================================
            # 16. MINIMUM CGPA REQUIREMENT
            # =================================================
            #
            # Opportunity can require a minimum CGPA.
            #
            # Example:
            #
            # Student CGPA = 8.2
            # Minimum CGPA = 7.5
            #
            # Student is eligible.
            #
            # =================================================

            minimum_cgpa = round(
                float(
                    rng.uniform(
                        5.0,
                        9.0
                    )
                ),
                2
            )


            # =================================================
            # 17. CGPA ELIGIBILITY
            # =================================================
            #
            # 1 -> eligible
            # 0 -> not eligible
            #
            # This is a deterministic relationship between
            # student CGPA and opportunity requirement.
            #
            # =================================================

            cgpa_eligible = int(
                cgpa >= minimum_cgpa
            )


            # =================================================
            # 18. DEPARTMENT MATCH
            # =================================================
            #
            # Represents whether the student's department
            # matches the opportunity's allowed department.
            #
            # This is synthetic data, so the value is generated
            # probabilistically.
            #
            # 75% probability -> match
            # 25% probability -> mismatch
            #
            # =================================================

            department_match = int(
                rng.choice(
                    [0, 1],
                    p=[0.25, 0.75]
                )
            )


            # =================================================
            # 19. OPPORTUNITY CATEGORIES
            # =================================================

            opportunity_type = str(
                rng.choice(
                    opportunity_types
                )
            )


            work_mode = str(
                rng.choice(
                    work_modes
                )
            )


            industry = str(
                rng.choice(
                    industries
                )
            )


            opportunity_role = str(
                rng.choice(
                    roles
                )
            )


            # =================================================
            # 20. SYNTHETIC MATCH SCORE
            # =================================================
            #
            # This creates a demonstration match score.
            #
            # IMPORTANT:
            #
            # This is NOT a real SkillBridge matching formula.
            #
            # It is only used to create a meaningful synthetic
            # target for Linear Regression.
            #
            # Components:
            #
            # Skill coverage          -> 20%
            # Weighted skill match    -> 15%
            # Mandatory coverage      -> 15%
            # CGPA eligibility        -> 10%
            # Department match        -> 10%
            # Projects                -> 10%
            # Proficiency             -> 10%
            # Profile completion      -> 10%
            #
            # Total = 100%
            #
            # Random noise is added to avoid making the dataset
            # perfectly deterministic.
            #
            # =================================================

            match_score = (

                # Skill coverage contribution.
                20 * skill_coverage

                +

                # Importance-weighted skill contribution.
                15 * weighted_skill_match

                +

                # Mandatory skills contribution.
                15 * mandatory_coverage

                +

                # CGPA eligibility contribution.
                10 * cgpa_eligible

                +

                # Department compatibility contribution.
                10 * department_match

                +

                # Project experience contribution.
                10 * min(
                    project_count / 5,
                    1
                )

                +

                # Average skill proficiency contribution.
                10 * min(
                    average_proficiency / 5,
                    1
                )

                +

                # Profile completeness contribution.
                10 * min(
                    profile_completion / 100,
                    1
                )

                +

                # Controlled random noise.
                rng.normal(
                    0,
                    5
                )
            )


            # -------------------------------------------------
            # Keep match score inside 0-100.
            # -------------------------------------------------

            match_score = float(
                np.clip(
                    match_score,
                    0,
                    100
                )
            )


            # =================================================
            # 21. SYNTHETIC OUTCOME SIGNAL
            # =================================================
            #
            # This creates a synthetic signal for classification
            # models:
            #
            # Logistic Regression
            # KNN
            # Decision Tree
            # Random Forest
            #
            # The signal is influenced by:
            #
            # - skill coverage
            # - mandatory skill coverage
            # - CGPA eligibility
            # - department match
            # - project experience
            # - proficiency
            #
            # Random noise prevents the dataset from becoming
            # perfectly deterministic.
            #
            # IMPORTANT:
            #
            # This is NOT an actual hiring probability.
            #
            # =================================================

            outcome_signal = (

                # Skill coverage.
                0.30 * skill_coverage

                +

                # Mandatory skill coverage.
                0.25 * mandatory_coverage

                +

                # CGPA eligibility.
                0.15 * cgpa_eligible

                +

                # Department compatibility.
                0.10 * department_match

                +

                # Project experience.
                0.10 * min(
                    project_count / 5,
                    1
                )

                +

                # Skill proficiency.
                0.10 * min(
                    average_proficiency / 5,
                    1
                )

                +

                # Controlled noise.
                rng.normal(
                    0,
                    0.12
                )
            )


            # =================================================
            # 22. SYNTHETIC CLASSIFICATION LABEL
            # =================================================
            #
            # If the generated signal crosses the threshold,
            # classify the record as positive.
            #
            #     1 -> positive outcome
            #     0 -> negative outcome
            #
            # This is ONLY for ML demonstration.
            #
            # It does NOT represent actual selection criteria.
            #
            # =================================================

            outcome_label = int(
                outcome_signal >= 0.48
            )


            # =================================================
            # 23. CREATE DATASET ROW
            # =================================================
            #
            # The following feature names intentionally match
            # the feature lists used by train_models.py.
            #
            # This ensures that the demo dataset can directly
            # pass through the existing ML training pipeline.
            #
            # =================================================

            rows.append({

                # ------------------------------------------------
                # Student identification
                # ------------------------------------------------
                #
                # Used for grouped train/test splitting.
                # The same student's records should not be
                # randomly distributed across both train and test.
                #
                # ------------------------------------------------

                "student_id":
                    student_id,


                # ------------------------------------------------
                # Student academic features
                # ------------------------------------------------

                "cgpa":
                    cgpa,

                "cgpa_missing":
                    0,

                "year_of_study":
                    year,

                "graduation_year":
                    2027 + (4 - year),


                # ------------------------------------------------
                # Profile features
                # ------------------------------------------------

                "profile_completion":
                    profile_completion,


                # ------------------------------------------------
                # Skill features
                # ------------------------------------------------

                "student_skill_count":
                    skill_count,

                "verified_skill_count":
                    verified_count,

                "average_proficiency":
                    average_proficiency,


                # ------------------------------------------------
                # Project features
                # ------------------------------------------------

                "project_count":
                    project_count,

                "technology_count":
                    technology_count,


                # ------------------------------------------------
                # Opportunity eligibility
                # ------------------------------------------------

                "minimum_cgpa":
                    minimum_cgpa,

                "cgpa_eligible":
                    cgpa_eligible,

                "department_match":
                    department_match,


                # ------------------------------------------------
                # Required skill information
                # ------------------------------------------------

                "required_skill_count":
                    required_count,

                "matched_skill_count":
                    matched_count,

                "missing_skill_count":
                    missing_count,


                # ------------------------------------------------
                # Skill matching features
                # ------------------------------------------------

                "skill_coverage":
                    skill_coverage,

                "weighted_skill_match":
                    weighted_skill_match,

                "mandatory_coverage":
                    mandatory_coverage,

                "mandatory_skill_count":
                    mandatory_count,


                # ------------------------------------------------
                # Student categorical features
                # ------------------------------------------------

                "department":
                    department,

                "preferred_role":
                    preferred_role,

                "preferred_location":
                    preferred_location,


                # ------------------------------------------------
                # Opportunity categorical features
                # ------------------------------------------------

                "opportunity_type":
                    opportunity_type,

                "work_mode":
                    work_mode,

                "industry":
                    industry,

                "opportunity_role":
                    opportunity_role,


                # ------------------------------------------------
                # Regression target
                # ------------------------------------------------
                #
                # Used by Linear Regression.
                #
                # Model learns:
                #
                # Student + Opportunity Features
                #              ↓
                #         Match Score
                #
                # ------------------------------------------------

                "match_score":
                    match_score,


                # ------------------------------------------------
                # Classification target
                # ------------------------------------------------
                #
                # Used by:
                #
                # Logistic Regression
                # KNN
                # Decision Tree
                # Random Forest
                #
                # ------------------------------------------------

                "outcome_label":
                    outcome_label,


                # ------------------------------------------------
                # Human-readable status
                # ------------------------------------------------
                #
                # Synthetic equivalent of an application status.
                #
                # ------------------------------------------------

                "status": (
                    "selected"
                    if outcome_label == 1
                    else "rejected"
                ),


                # ------------------------------------------------
                # Skill gaps
                # ------------------------------------------------
                #
                # Kept as an empty list in this synthetic dataset.
                #
                # Real SkillBridge records can contain actual
                # missing skills calculated from StudentSkill
                # and OpportunitySkill.
                #
                # ------------------------------------------------

                "skill_gaps":
                    [],
            })


    # ========================================================
    # 24. CONVERT LIST OF ROWS TO PANDAS DATAFRAME
    # ========================================================
    #
    # Each dictionary = one ML record.
    #
    # Example:
    #
    #     rows
    #       ↓
    #     pandas.DataFrame
    #
    # ========================================================

    return pd.DataFrame(
        rows
    )


# ============================================================
# 25. DIRECT EXECUTION / DATASET TEST
# ============================================================
#
# This block runs only when this file itself is executed:
#
#     python demo_dataset.py
#
# It does NOT execute when the function is imported by
# train_models.py.
#
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # Generate default demo dataset.
    #
    # Default:
    #
    # 150 students
    # ×
    # 4 opportunities
    #
    # = 600 records
    # --------------------------------------------------------

    df = generate_demo_dataset()


    # --------------------------------------------------------
    # Display basic dataset information.
    # --------------------------------------------------------

    print(
        "SYNTHETIC DEMONSTRATION DATASET"
    )

    print(
        "--------------------------------"
    )


    # Total number of generated records.
    print(
        "Total records:",
        len(df)
    )


    # Number of unique synthetic students.
    print(
        "Unique students:",
        df["student_id"].nunique()
    )


    # --------------------------------------------------------
    # Show classification target distribution.
    # --------------------------------------------------------
    #
    # This helps verify that both classes exist:
    #
    #     0 -> negative
    #     1 -> positive
    #
    # This is important because classification models need
    # both classes for meaningful training.
    # --------------------------------------------------------

    print(
        "\nOutcome distribution:"
    )

    print(
        df["outcome_label"].value_counts()
    )


    # --------------------------------------------------------
    # Display first five generated records.
    # --------------------------------------------------------

    print(
        "\nFirst five records:"
    )

    print(
        df.head()
    )


    # --------------------------------------------------------
    # Final warning.
    # --------------------------------------------------------
    #
    # This prevents demo/synthetic records from being
    # accidentally presented as real SkillBridge data.
    # --------------------------------------------------------

    print(
        "\nReminder: These are synthetic records, "
        "not actual SkillBridge applications."
    )