"""
Idempotent seed script for SkillBridge demo data.
Safe to re-run: checks for existing records before creating new ones.
Usage:

    cd backend

    python seed.py

"""

from datetime import datetime, timedelta, timezone
from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models import *  # noqa: F401,F403
from app.utils.constants import DEFAULT_SKILLS
from app.utils.seed_data import PYTHON_QUESTIONS, SQL_QUESTIONS

Base.metadata.create_all(bind=engine)
db = SessionLocal()
def get_or_create_user(full_name, email, password, role, is_verified=True):

    user = db.query(User).filter(User.email == email).first()

    if user:

        return user, False

    user = User(full_name=full_name, email=email, password_hash=hash_password(password),

                role=role, is_verified=is_verified)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user, True
def get_or_create_skill(name, category):
    skill = db.query(Skill).filter(Skill.name == name).first()
    if skill:
        return skill
    skill = Skill(name=name, category=category)
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return skill
def main():
    print("Seeding skills...")
    skill_map = {}
    for name, category in DEFAULT_SKILLS:
        skill_map[name] = get_or_create_skill(name, category)
    print("Seeding demo accounts...")
    admin_user, _ = get_or_create_user("Admin User", "admin@gmail.com", "Admin@123", "admin")

    student_user, student_created = get_or_create_user(
        "Student User", "student@gmail.com", "Student@123", "student"

    )
    student_profile = db.query(StudentProfile).filter(StudentProfile.user_id == student_user.id).first()
    if not student_profile:
        student_profile = StudentProfile(
            user_id=student_user.id,
            college_name="Demo Institute of Technology",
            department="Computer Science and Engineering",
            year_of_study=3,
            graduation_year=2027,
            cgpa=8.2,
            preferred_role="Data Analyst",
            preferred_location="Bengaluru",
            bio="Aspiring data analyst passionate about turning data into decisions.",
            profile_visibility="visible_after_application_only",
            allow_resume_view=True,
            allow_academic_details_view=True,
            allow_company_contact=False,
            profile_completion_percentage=70,
        )
        db.add(student_profile)
        db.commit()
        db.refresh(student_profile)

    student_skills_seed = [
        ("Python", 4), ("SQL", 2), ("Statistics", 3), ("Pandas", 3), ("Power BI", 1), ("Communication", 3),
    ]
    for name, level in student_skills_seed:
        existing = db.query(StudentSkill).filter(

            StudentSkill.student_id == student_profile.id, StudentSkill.skill_id == skill_map[name].id

        ).first()

        if not existing:

            db.add(StudentSkill(

                student_id=student_profile.id, skill_id=skill_map[name].id,

                proficiency_level=level, source="self_declared"

            ))

    db.commit()



    # A second private student profile for privacy testing

    private_student_user, _ = get_or_create_user(

        "Virat Kohli", "privatestudent@gmail.com", "Student@123", "student"

    )

    private_profile = db.query(StudentProfile).filter(StudentProfile.user_id == private_student_user.id).first()

    if not private_profile:

        private_profile = StudentProfile(

            user_id=private_student_user.id,

            college_name="Demo Institute of Technology",

            department="Electronics and Communication",

            year_of_study=2, graduation_year=2028, cgpa=7.5,

            preferred_role="Embedded Systems Intern",

            profile_visibility="private",

            allow_resume_view=False, allow_academic_details_view=False, allow_company_contact=False,

        )

        db.add(private_profile)

        db.commit()



    company_user, _ = get_or_create_user(

        "InsightWorks HR", "company@skillbridge.demo", "Company@123", "company", is_verified=True

    )

    company_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == company_user.id).first()

    if not company_profile:

        company_profile = CompanyProfile(

            user_id=company_user.id, company_name="InsightWorks Analytics",

            company_website="https://insightworks.example.com",

            company_description="A data analytics and business intelligence consultancy.",

            industry="Data Analytics", company_size="51-200", headquarters_location="Bengaluru, India",

            is_verified=True,

        )

        db.add(company_profile)

        db.commit()

        db.refresh(company_profile)



    faculty_user, _ = get_or_create_user(

        "Dr. Neha Kapoor", "faculty@gmail.com", "Faculty@123", "faculty"

    )

    faculty_profile = db.query(FacultyProfile).filter(FacultyProfile.user_id == faculty_user.id).first()

    if not faculty_profile:

        db.add(FacultyProfile(

            user_id=faculty_user.id, college_name="Demo Institute of Technology",

            department="Computer Science and Engineering", designation="Placement Coordinator",

        ))

        db.commit()



    print("Seeding opportunities...")

    opportunities_seed = [

        {

            "title": "Data Analyst Intern", "opportunity_type": "internship", "location": "Bengaluru",

            "work_mode": "hybrid", "stipend_or_salary": "₹25,000/month", "duration": "6 months",

            "openings": 3, "minimum_cgpa": 7.0,

            "description": "Work with the analytics team to build dashboards and reports for enterprise clients.",

            "skills": [("Python", 4, 5, True), ("SQL", 4, 5, True), ("Statistics", 3, 4, True),

                       ("Power BI", 3, 3, False), ("Communication", 3, 2, False)],

        },

        {

            "title": "Python Backend Intern", "opportunity_type": "internship", "location": "Remote",

            "work_mode": "remote", "stipend_or_salary": "₹20,000/month", "duration": "3 months",

            "openings": 2, "minimum_cgpa": 6.5,

            "description": "Build and maintain REST APIs using Python and FastAPI for our internal tools.",

            "skills": [("Python", 4, 5, True), ("FastAPI", 3, 4, True), ("SQL", 2, 2, False), ("Git", 2, 2, False)],

        },

        {

            "title": "Frontend React Intern", "opportunity_type": "internship", "location": "Pune",

            "work_mode": "onsite", "stipend_or_salary": "₹18,000/month", "duration": "4 months",

            "openings": 2, "minimum_cgpa": None,

            "description": "Develop responsive user interfaces using React and Tailwind CSS.",

            "skills": [("React", 3, 5, True), ("JavaScript", 3, 5, True), ("CSS", 2, 3, False), ("HTML", 2, 2, False)],

        },

        {

            "title": "Cybersecurity Intern", "opportunity_type": "internship", "location": "Hyderabad",

            "work_mode": "onsite", "stipend_or_salary": "₹22,000/month", "duration": "6 months",

            "openings": 1, "minimum_cgpa": 7.5,

            "description": "Assist the security team with vulnerability assessments and network monitoring.",

            "skills": [("Cybersecurity Fundamentals", 3, 5, True), ("Networking", 3, 4, True), ("Linux", 2, 3, False)],

        },

        {

            "title": "Junior Data Scientist", "opportunity_type": "full_time", "location": "Bengaluru",

            "work_mode": "hybrid", "stipend_or_salary": "₹8-12 LPA", "duration": "Full-time",

            "openings": 2, "minimum_cgpa": 7.5,

            "description": "Build and deploy machine learning models to solve real business problems.",

            "skills": [("Python", 4, 5, True), ("Machine Learning", 3, 5, True), ("Statistics", 4, 4, True),

                       ("SQL", 3, 3, False), ("Pandas", 3, 3, False)],

        },

    ]



    created_opportunities = []

    for opp_data in opportunities_seed:

        existing = db.query(Opportunity).filter(

            Opportunity.title == opp_data["title"], Opportunity.company_id == company_profile.id

        ).first()

        if existing:

            created_opportunities.append(existing)

            continue

        opp = Opportunity(

            company_id=company_profile.id, title=opp_data["title"], description=opp_data["description"],

            opportunity_type=opp_data["opportunity_type"], location=opp_data["location"],

            work_mode=opp_data["work_mode"], stipend_or_salary=opp_data["stipend_or_salary"],

            duration=opp_data["duration"], openings=opp_data["openings"],

            minimum_cgpa=opp_data["minimum_cgpa"],

            deadline=datetime.now(timezone.utc) + timedelta(days=45),

            status="active",

        )

        db.add(opp)

        db.commit()

        db.refresh(opp)

        for skill_name, req_level, weight, mandatory in opp_data["skills"]:

            db.add(OpportunitySkill(

                opportunity_id=opp.id, skill_id=skill_map[skill_name].id,

                required_level=req_level, importance_weight=weight, is_mandatory=mandatory,

            ))

        db.commit()

        created_opportunities.append(opp)



    print("Seeding applications...")

    from app.services.matching import compute_match



    data_analyst_opp = next(o for o in created_opportunities if o.title == "Data Analyst Intern")

    python_backend_opp = next(o for o in created_opportunities if o.title == "Python Backend Intern")

    junior_ds_opp = next(o for o in created_opportunities if o.title == "Junior Data Scientist")



    def get_or_create_application(student_id, opportunity, status):

        existing = db.query(Application).filter(

            Application.student_id == student_id, Application.opportunity_id == opportunity.id

        ).first()

        if existing:

            existing.status = status

            db.commit()

            return existing

        match = compute_match(db, student_profile, opportunity)

        app_ = Application(

            student_id=student_id, opportunity_id=opportunity.id,

            match_score=match["match_score"], status=status,

            cover_letter="I'm excited to apply for this opportunity and contribute to your team.",

        )

        db.add(app_)

        db.commit()

        db.refresh(app_)

        return app_



    app1 = get_or_create_application(student_profile.id, data_analyst_opp, "internship_completed")

    app2 = get_or_create_application(student_profile.id, python_backend_opp, "interview")

    app3 = get_or_create_application(student_profile.id, junior_ds_opp, "applied")



    print("Seeding industry feedback...")

    existing_feedback = db.query(IndustryFeedback).filter(IndustryFeedback.application_id == app1.id).first()

    if not existing_feedback:

        db.add(IndustryFeedback(

            application_id=app1.id, company_id=company_profile.id, student_id=student_profile.id,

            opportunity_id=data_analyst_opp.id, feedback_stage="internship_completion",

            technical_skills_rating=4, communication_rating=4, problem_solving_rating=5,

            teamwork_rating=4, professionalism_rating=5,

            strengths="Strong analytical thinking, quick learner, delivered high-quality dashboards.",

            improvement_areas="Could improve SQL query optimization for large datasets.",

            recommended_skills="Advanced SQL, Data Warehousing",

            comments="A pleasure to have on the team. Would recommend for future full-time roles.",

            is_visible_to_student=True,

        ))

        db.commit()



    print("Seeding assessments...")



    def seed_assessment(title, skill_name, difficulty, description, questions):

        existing = db.query(Assessment).filter(Assessment.title == title).first()

        if existing:

            return existing

        assessment = Assessment(

            title=title, skill_id=skill_map[skill_name].id, description=description,

            difficulty=difficulty, duration_minutes=15,

        )

        db.add(assessment)

        db.commit()

        db.refresh(assessment)

        for q in questions:

            db.add(AssessmentQuestion(assessment_id=assessment.id, **q))

        db.commit()

        return assessment



    seed_assessment(

        "Python Fundamentals Assessment", "Python", "beginner",

        "Test your foundational knowledge of Python syntax, data types, and control flow.",

        PYTHON_QUESTIONS,

    )

    seed_assessment(

        "SQL Fundamentals Assessment", "SQL", "beginner",

        "Test your foundational knowledge of SQL queries, joins, and database concepts.",

        SQL_QUESTIONS,

    )



    print("\nSeed complete. Demo accounts:")

    print("  Admin:    admin@gmail.com / Admin@123")

    print("  Student:  student@gmail.com / Student@123")

    print("  Company:  company@gmail.com / Company@123")

    print("  Faculty:  faculty@gmail.com / Faculty@123")

    print("  Private student (privacy testing): privatestudent@gmail.com / Student@123")

if __name__ == "__main__":

    main()

    db.close()
