
from datetime import datetime, timedelta

from app.core.database import SessionLocal
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.profile import CompanyProfile
from app.models.skill import Skill


SAMPLE_OPPORTUNITIES = [
    {
        "title": "Python Developer Intern",
        "description": "Work on Python applications, REST APIs, testing, and backend development.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹15,000–₹25,000/month",
        "duration": "3 months",
        "openings": 3,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT, AI/ML",
        "skills": ["Python", "FastAPI", "SQL"],
    },
    {
        "title": "Frontend React Developer Intern",
        "description": "Build responsive web interfaces using React, JavaScript, HTML, and CSS.",
        "opportunity_type": "internship",
        "location": "Pune",
        "work_mode": "remote",
        "stipend_or_salary": "₹12,000–₹20,000/month",
        "duration": "3 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["React", "JavaScript", "HTML", "CSS"],
    },
    {
        "title": "Java Backend Developer Intern",
        "description": "Help develop backend services, database integrations, and REST APIs.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "onsite",
        "stipend_or_salary": "₹18,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT",
        "skills": ["Java", "SQL", "Git"],
    },
    {
        "title": "Data Science Intern",
        "description": "Analyze datasets and build data visualizations and predictive models.",
        "opportunity_type": "internship",
        "location": "Delhi",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹20,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["Python", "Pandas", "Statistics", "Machine Learning"],
    },
    {
        "title": "Machine Learning Intern",
        "description": "Assist with model training, feature engineering, and evaluation.",
        "opportunity_type": "internship",
        "location": "Mumbai",
        "work_mode": "remote",
        "stipend_or_salary": "₹20,000–₹30,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["Python", "Machine Learning", "Statistics"],
    },
    {
        "title": "Cybersecurity Intern",
        "description": "Assist with security assessments, network monitoring, and vulnerability analysis.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "onsite",
        "stipend_or_salary": "₹15,000/month",
        "duration": "3 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT, Cybersecurity",
        "skills": ["Linux", "Networking", "Cybersecurity Fundamentals"],
    },
    {
        "title": "Cloud Engineering Intern",
        "description": "Learn cloud deployment, infrastructure basics, and application monitoring.",
        "opportunity_type": "internship",
        "location": "Noida",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹18,000/month",
        "duration": "3 months",
        "openings": 2,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT",
        "skills": ["Linux", "Python", "Git"],
    },
    {
        "title": "Full Stack Developer",
        "description": "Develop and maintain web applications across frontend and backend systems.",
        "opportunity_type": "full_time",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹6–9 LPA",
        "duration": "Full-time",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["React", "JavaScript", "Python", "SQL"],
    },
    {
        "title": "Junior Data Analyst",
        "description": "Prepare reports, analyze business data, and build dashboards.",
        "opportunity_type": "full_time",
        "location": "Pune",
        "work_mode": "onsite",
        "stipend_or_salary": "₹4–6 LPA",
        "duration": "Full-time",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["SQL", "Python", "Statistics", "Power BI"],
    },
    {
        "title": "Software Development Intern",
        "description": "Contribute to software features, debugging, code reviews, and testing.",
        "opportunity_type": "internship",
        "location": "Chennai",
        "work_mode": "onsite",
        "stipend_or_salary": "₹15,000/month",
        "duration": "3 months",
        "openings": 3,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["C++", "Data Structures", "Git"],
    },
    {
        "title": "DevOps Intern",
        "description": "Assist with CI/CD pipelines, deployment automation, and Linux environments.",
        "opportunity_type": "internship",
        "location": "Gurugram",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹18,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Linux", "Git", "Python"],
    },
    {
        "title": "UI/UX Design Intern",
        "description": "Create wireframes, prototypes, and user-friendly digital experiences.",
        "opportunity_type": "internship",
        "location": "Delhi",
        "work_mode": "remote",
        "stipend_or_salary": "₹12,000/month",
        "duration": "3 months",
        "openings": 1,
        "minimum_cgpa": 6.0,
        "allowed_departments": "All departments",
        "skills": ["Figma", "UI/UX Design"],
    },
]


def main():
    db = SessionLocal()

    try:
        companies = db.query(CompanyProfile).order_by(CompanyProfile.id).all()
        skills = db.query(Skill).filter(Skill.is_active.is_(True)).all()

        if not companies:
            print("Stopped: no company profiles exist.")
            return

        skill_by_name = {skill.name.strip().lower(): skill for skill in skills}

        if not skill_by_name:
            print("Stopped: no active skills exist.")
            return

        company_index = 0
        added = 0
        skipped = 0

        for index, sample in enumerate(SAMPLE_OPPORTUNITIES):
            # Avoid adding the same sample title twice for the same company.
            title = sample["title"]
            exists = (
                db.query(Opportunity)
                .filter(
                    Opportunity.company_id == companies[company_index].id,
                    Opportunity.title == title,
                )
                .first()
            )

            if exists:
                skipped += 1
                company_index = (company_index + 1) % len(companies)
                continue

            matched_skills = []
            missing_skills = []

            for skill_name in sample["skills"]:
                skill = skill_by_name.get(skill_name.lower())
                if skill:
                    matched_skills.append(skill)
                else:
                    missing_skills.append(skill_name)

            if missing_skills:
                print(
                    f"Skipping '{title}': skills not found: "
                    + ", ".join(missing_skills)
                )
                skipped += 1
                company_index = (company_index + 1) % len(companies)
                continue

            data = {key: value for key, value in sample.items() if key != "skills"}
            data["deadline"] = datetime.now() + timedelta(days=30 + index)

            opportunity = Opportunity(
                company_id=companies[company_index].id,
                status="active",
                **data,
            )
            db.add(opportunity)
            db.flush()

            for skill in matched_skills:
                db.add(
                    OpportunitySkill(
                        opportunity_id=opportunity.id,
                        skill_id=skill.id,
                        required_level=3,
                        importance_weight=3,
                        is_mandatory=False,
                    )
                )

            added += 1
            company_index = (company_index + 1) % len(companies)

        db.commit()

        total = db.query(Opportunity).count()
        active = (
            db.query(Opportunity)
            .filter(Opportunity.status == "active")
            .count()
        )

        print(f"New opportunities added: {added}")
        print(f"Samples skipped: {skipped}")
        print(f"Total opportunities now: {total}")
        print(f"Active opportunities now: {active}")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
