from datetime import datetime, timedelta

from app.core.database import SessionLocal
from app.models.opportunity import Opportunity, OpportunitySkill
from app.models.profile import CompanyProfile
from app.models.skill import Skill


# ============================================================
# SKILLBRIDGE OPPORTUNITY UNIVERSE
# ============================================================
# These are ADDITIVE demo opportunities.
# Existing opportunities are never deleted or modified.
#
# We intentionally reuse skills already present in the project
# so this script does not require a database migration.
# ============================================================

SAMPLE_OPPORTUNITIES = [

    # --------------------------------------------------------
    # AI / ML
    # --------------------------------------------------------

    {
        "title": "AI Research Intern",
        "description": "Work on machine learning experiments, model evaluation, feature engineering, and AI research prototypes.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹25,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.5,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["Python", "Machine Learning", "Statistics"],
    },

    {
        "title": "Computer Vision Intern",
        "description": "Build computer vision prototypes, process datasets, and experiment with machine learning pipelines.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "remote",
        "stipend_or_salary": "₹22,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, AI/ML",
        "skills": ["Python", "Machine Learning", "Statistics"],
    },

    {
        "title": "ML Data Analyst Intern",
        "description": "Prepare datasets, perform statistical analysis, build predictive models, and communicate analytical findings.",
        "opportunity_type": "internship",
        "location": "Pune",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹20,000/month",
        "duration": "4 months",
        "openings": 3,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["Python", "Pandas", "Statistics", "Machine Learning"],
    },

    {
        "title": "AI Product Engineering Intern",
        "description": "Build AI-powered application features by combining Python, machine learning, APIs, and data analysis.",
        "opportunity_type": "internship",
        "location": "Noida",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹24,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["Python", "Machine Learning", "FastAPI", "SQL"],
    },

    # --------------------------------------------------------
    # BACKEND / SOFTWARE
    # --------------------------------------------------------

    {
        "title": "Backend API Engineer Intern",
        "description": "Design REST APIs, integrate databases, implement authentication, and develop scalable backend services.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "remote",
        "stipend_or_salary": "₹22,000/month",
        "duration": "5 months",
        "openings": 3,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "FastAPI", "SQL", "Git"],
    },

    {
        "title": "API Integration Intern",
        "description": "Build backend integrations between web applications, APIs, databases, and external services.",
        "opportunity_type": "internship",
        "location": "Delhi",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹18,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "FastAPI", "SQL", "Git"],
    },

    {
        "title": "Software Engineer Intern - Core Systems",
        "description": "Develop software components, debug applications, work with algorithms, and participate in code reviews.",
        "opportunity_type": "internship",
        "location": "Chennai",
        "work_mode": "onsite",
        "stipend_or_salary": "₹20,000/month",
        "duration": "6 months",
        "openings": 4,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["C++", "Data Structures", "Git"],
    },

    {
        "title": "C++ Systems Programming Intern",
        "description": "Work on performance-oriented software components, algorithms, debugging, and systems programming.",
        "opportunity_type": "internship",
        "location": "Pune",
        "work_mode": "onsite",
        "stipend_or_salary": "₹24,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["C++", "Data Structures", "Git"],
    },

    # --------------------------------------------------------
    # FULL STACK / FRONTEND
    # --------------------------------------------------------

    {
        "title": "Full Stack Product Intern",
        "description": "Build complete web application features across frontend interfaces, backend APIs, and relational databases.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹25,000/month",
        "duration": "6 months",
        "openings": 3,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT",
        "skills": ["React", "JavaScript", "Python", "SQL"],
    },

    {
        "title": "React Product Developer Intern",
        "description": "Develop modern web interfaces, reusable components, responsive layouts, and interactive product experiences.",
        "opportunity_type": "internship",
        "location": "Mumbai",
        "work_mode": "remote",
        "stipend_or_salary": "₹18,000/month",
        "duration": "4 months",
        "openings": 3,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["React", "JavaScript", "HTML", "CSS"],
    },

    {
        "title": "Frontend Performance Intern",
        "description": "Improve frontend performance, responsive behavior, accessibility, and user experience.",
        "opportunity_type": "internship",
        "location": "Gurugram",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹16,000/month",
        "duration": "3 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT",
        "skills": ["React", "JavaScript", "HTML", "CSS"],
    },

    # --------------------------------------------------------
    # DATA / ANALYTICS
    # --------------------------------------------------------

    {
        "title": "Business Intelligence Intern",
        "description": "Analyze business data, create dashboards, identify trends, and communicate actionable insights.",
        "opportunity_type": "internship",
        "location": "Gurugram",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹18,000/month",
        "duration": "4 months",
        "openings": 3,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT, Statistics, Business",
        "skills": ["SQL", "Power BI", "Statistics", "Python"],
    },

    {
        "title": "Product Data Analyst Intern",
        "description": "Analyze product usage data, build analytical reports, identify user behavior patterns, and support product decisions.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "remote",
        "stipend_or_salary": "₹22,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["SQL", "Python", "Statistics", "Power BI"],
    },

    {
        "title": "Data Visualization Intern",
        "description": "Transform raw datasets into meaningful dashboards, visual reports, and decision-support analytics.",
        "opportunity_type": "internship",
        "location": "Delhi",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹17,000/month",
        "duration": "3 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["Python", "Pandas", "Statistics", "Power BI"],
    },

    # --------------------------------------------------------
    # CYBERSECURITY
    # --------------------------------------------------------

    {
        "title": "Security Operations Intern",
        "description": "Monitor security events, investigate suspicious activity, and assist with security operations workflows.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "onsite",
        "stipend_or_salary": "₹20,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT, Cybersecurity",
        "skills": ["Linux", "Networking", "Cybersecurity Fundamentals"],
    },

    {
        "title": "Application Security Intern",
        "description": "Assist with application security reviews, vulnerability identification, and secure development practices.",
        "opportunity_type": "internship",
        "location": "Pune",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹21,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT, Cybersecurity",
        "skills": ["Cybersecurity Fundamentals", "Networking", "Linux"],
    },

    {
        "title": "Network Security Intern",
        "description": "Assist with network monitoring, Linux systems, security analysis, and infrastructure protection.",
        "opportunity_type": "internship",
        "location": "Noida",
        "work_mode": "onsite",
        "stipend_or_salary": "₹19,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT, Cybersecurity",
        "skills": ["Networking", "Linux", "Cybersecurity Fundamentals"],
    },

    # --------------------------------------------------------
    # CLOUD / DEVOPS
    # --------------------------------------------------------

    {
        "title": "Cloud Application Intern",
        "description": "Deploy applications, manage Linux environments, automate workflows, and work with application infrastructure.",
        "opportunity_type": "internship",
        "location": "Noida",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹21,000/month",
        "duration": "5 months",
        "openings": 3,
        "minimum_cgpa": 6.5,
        "allowed_departments": "CSE, IT",
        "skills": ["Linux", "Python", "Git"],
    },

    {
        "title": "DevOps Automation Intern",
        "description": "Build automation workflows, support CI/CD processes, manage Linux environments, and improve deployment reliability.",
        "opportunity_type": "internship",
        "location": "Gurugram",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹23,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Linux", "Git", "Python"],
    },

    {
        "title": "Infrastructure Automation Intern",
        "description": "Automate infrastructure operations, develop scripts, monitor environments, and improve engineering workflows.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "onsite",
        "stipend_or_salary": "₹25,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "Linux", "Git"],
    },

    # --------------------------------------------------------
    # UI / UX
    # --------------------------------------------------------

    {
        "title": "Product Design Intern",
        "description": "Design user journeys, wireframes, prototypes, and polished interfaces for digital products.",
        "opportunity_type": "internship",
        "location": "Delhi",
        "work_mode": "remote",
        "stipend_or_salary": "₹15,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "All departments",
        "skills": ["Figma", "UI/UX Design"],
    },

    {
        "title": "UX Research & Design Intern",
        "description": "Research user needs, analyze product experiences, create prototypes, and improve usability.",
        "opportunity_type": "internship",
        "location": "Mumbai",
        "work_mode": "remote",
        "stipend_or_salary": "₹16,000/month",
        "duration": "4 months",
        "openings": 2,
        "minimum_cgpa": 6.0,
        "allowed_departments": "All departments",
        "skills": ["Figma", "UI/UX Design"],
    },

    # --------------------------------------------------------
    # HYBRID / HIGH-VALUE CROSS-DOMAIN ROLES
    # --------------------------------------------------------

    {
        "title": "AI Backend Engineer Intern",
        "description": "Build AI-powered backend services using APIs, machine learning workflows, databases, and Python.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹28,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.5,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["Python", "FastAPI", "Machine Learning", "SQL"],
    },

    {
        "title": "Data Engineering Intern",
        "description": "Build data processing workflows, clean datasets, develop analytical pipelines, and support data-driven applications.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹24,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "SQL", "Pandas", "Git"],
    },

    {
        "title": "AI Analytics Product Intern",
        "description": "Combine machine learning, statistics, analytics, and product thinking to solve business intelligence problems.",
        "opportunity_type": "internship",
        "location": "Pune",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹23,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, AI/ML, IT, Statistics",
        "skills": ["Python", "Machine Learning", "Statistics", "Power BI"],
    },

    {
        "title": "Secure Software Engineering Intern",
        "description": "Develop software while applying secure coding practices, Linux fundamentals, networking, and version control.",
        "opportunity_type": "internship",
        "location": "Chennai",
        "work_mode": "onsite",
        "stipend_or_salary": "₹22,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT, Cybersecurity",
        "skills": ["C++", "Git", "Linux", "Cybersecurity Fundamentals"],
    },

    {
        "title": "Technical Product Engineering Intern",
        "description": "Work across software development, APIs, databases, product interfaces, and technical problem solving.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹26,000/month",
        "duration": "6 months",
        "openings": 3,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "React", "SQL", "Git"],
    },

    {
        "title": "Software Analytics Engineer Intern",
        "description": "Combine software development and data analytics to build internal tools, dashboards, and data-driven workflows.",
        "opportunity_type": "internship",
        "location": "Gurugram",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹24,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT, Statistics",
        "skills": ["Python", "SQL", "Pandas", "Git"],
    },

    {
        "title": "AI Platform Engineering Intern",
        "description": "Develop infrastructure and backend components for machine learning applications and AI-powered platforms.",
        "opportunity_type": "internship",
        "location": "Hyderabad",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹30,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.5,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["Python", "FastAPI", "Machine Learning", "Git"],
    },

    {
        "title": "Full Stack AI Application Intern",
        "description": "Build full-stack applications that integrate machine learning capabilities with modern web interfaces and APIs.",
        "opportunity_type": "internship",
        "location": "Bengaluru",
        "work_mode": "remote",
        "stipend_or_salary": "₹27,000/month",
        "duration": "6 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, AI/ML, IT",
        "skills": ["React", "Python", "FastAPI", "Machine Learning"],
    },

    {
        "title": "Data-Driven Product Engineering Intern",
        "description": "Build product features backed by analytics, SQL, Python, dashboards, and software engineering practices.",
        "opportunity_type": "internship",
        "location": "Mumbai",
        "work_mode": "hybrid",
        "stipend_or_salary": "₹25,000/month",
        "duration": "5 months",
        "openings": 2,
        "minimum_cgpa": 7.0,
        "allowed_departments": "CSE, IT",
        "skills": ["Python", "SQL", "React", "Power BI"],
    },
]


def main():
    db = SessionLocal()

    try:
        companies = db.query(CompanyProfile).order_by(CompanyProfile.id).all()

        skills = (
            db.query(Skill)
            .filter(Skill.is_active.is_(True))
            .all()
        )

        if not companies:
            print("Stopped: no company profiles exist.")
            return

        if not skills:
            print("Stopped: no active skills exist.")
            return

        skill_by_name = {
            skill.name.strip().lower(): skill
            for skill in skills
        }

        company_index = 0
        added = 0
        skipped = 0

        for index, sample in enumerate(SAMPLE_OPPORTUNITIES):

            title = sample["title"]

            # ------------------------------------------------
            # Duplicate protection
            # ------------------------------------------------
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

            # ------------------------------------------------
            # Resolve skills
            # ------------------------------------------------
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

            # ------------------------------------------------
            # Create opportunity
            # ------------------------------------------------
            data = {
                key: value
                for key, value in sample.items()
                if key != "skills"
            }

            data["deadline"] = (
                datetime.now() + timedelta(days=45 + index)
            )

            opportunity = Opportunity(
                company_id=companies[company_index].id,
                status="active",
                **data,
            )

            db.add(opportunity)
            db.flush()

            # ------------------------------------------------
            # Create opportunity-skill relationships
            # ------------------------------------------------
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

            print(
                f"Added: {title} "
                f"| Company ID: {companies[company_index].id}"
            )

            company_index = (
                company_index + 1
            ) % len(companies)

        db.commit()

        total = db.query(Opportunity).count()

        active = (
            db.query(Opportunity)
            .filter(Opportunity.status == "active")
            .count()
        )

        print()
        print("=" * 60)
        print("SKILLBRIDGE OPPORTUNITY EXPANSION COMPLETE")
        print("=" * 60)
        print(f"New opportunities added : {added}")
        print(f"Duplicates skipped      : {skipped}")
        print(f"Total opportunities     : {total}")
        print(f"Active opportunities    : {active}")
        print("=" * 60)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()