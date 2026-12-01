
from app.core.database import SessionLocal
from app.models.skill import Skill
from app.models.assessment import Assessment


# Assessment metadata only.
# Gemini will generate and insert the questions separately.

ASSESSMENTS = [
    {
        "title": "Python Fundamentals Assessment",
        "skill": "Python",
        "category": "Programming",
        "difficulty": "beginner",
        "description": "Evaluate Python syntax, data types, functions, collections, OOP, and advanced Python concepts.",
    },
    {
        "title": "SQL Fundamentals Assessment",
        "skill": "SQL",
        "category": "Databases",
        "difficulty": "beginner",
        "description": "Evaluate SQL queries, filtering, joins, grouping, aggregate functions, and subqueries.",
    },
    {
        "title": "Java Fundamentals Assessment",
        "skill": "Java",
        "category": "Programming",
        "difficulty": "beginner",
        "description": "Test Java syntax, variables, OOP, collections, exceptions, and advanced Java concepts.",
    },
    {
        "title": "C++ Fundamentals Assessment",
        "skill": "C++",
        "category": "Programming",
        "difficulty": "beginner",
        "description": "Test C++ syntax, data types, functions, pointers, memory management, and OOP.",
    },
    {
        "title": "Data Structures & Algorithms Assessment",
        "skill": "Data Structures and Algorithms",
        "category": "Computer Science",
        "difficulty": "intermediate",
        "description": "Evaluate searching, sorting, linked lists, stacks, queues, trees, graphs, and algorithm complexity.",
    },
    {
        "title": "DBMS Fundamentals Assessment",
        "skill": "DBMS",
        "category": "Databases",
        "difficulty": "intermediate",
        "description": "Test relational databases, keys, normalization, transactions, indexing, and database concepts.",
    },
    {
        "title": "Object-Oriented Programming Assessment",
        "skill": "Object-Oriented Programming",
        "category": "Computer Science",
        "difficulty": "intermediate",
        "description": "Assess encapsulation, inheritance, polymorphism, abstraction, SOLID principles, and design concepts.",
    },
    {
        "title": "HTML & CSS Fundamentals Assessment",
        "skill": "HTML and CSS",
        "category": "Web Development",
        "difficulty": "beginner",
        "description": "Test HTML elements, semantic markup, CSS selectors, layouts, Flexbox, Grid, and responsive design.",
    },
    {
        "title": "JavaScript Fundamentals Assessment",
        "skill": "JavaScript",
        "category": "Web Development",
        "difficulty": "beginner",
        "description": "Evaluate JavaScript variables, functions, arrays, DOM manipulation, promises, and asynchronous programming.",
    },
    {
        "title": "Machine Learning Fundamentals Assessment",
        "skill": "Machine Learning",
        "category": "AI and Data Science",
        "difficulty": "intermediate",
        "description": "Test regression, classification, clustering, model evaluation, overfitting, and dimensionality reduction.",
    },
]


def get_or_create_skill(db, name, category):
    skill = (
        db.query(Skill)
        .filter(Skill.name.ilike(name))
        .first()
    )

    if skill:
        if not skill.is_active:
            skill.is_active = True

        return skill

    skill = Skill(
        name=name,
        category=category,
        description=f"Knowledge and practical ability in {name}.",
        is_active=True,
    )

    db.add(skill)
    db.flush()

    return skill


def seed_assessments():
    db = SessionLocal()

    try:
        added = 0
        skipped = 0

        for item in ASSESSMENTS:

            existing = (
                db.query(Assessment)
                .filter(
                    Assessment.title == item["title"]
                )
                .first()
            )

            if existing:
                print(
                    f"SKIPPED (already exists): "
                    f"{item['title']}"
                )
                skipped += 1
                continue

            skill = get_or_create_skill(
                db,
                item["skill"],
                item["category"],
            )

            assessment = Assessment(
                title=item["title"],
                skill_id=skill.id,
                description=item["description"],
                difficulty=item["difficulty"],
                duration_minutes=15,
                is_active=True,
            )

            db.add(assessment)
            db.flush()

            print(f"ADDED: {item['title']}")

            added += 1

        db.commit()

        print("\n================================")
        print("ASSESSMENT SEEDING COMPLETED")
        print("================================")

        print(f"Assessments added: {added}")
        print(f"Assessments skipped: {skipped}")

        print("\nCurrent active assessments:")

        assessments = (
            db.query(Assessment)
            .filter(Assessment.is_active.is_(True))
            .order_by(Assessment.id)
            .all()
        )

        for assessment in assessments:
            print(
                f"- {assessment.title}"
            )

        print(f"\nTotal active assessments: {len(assessments)}")

        print("\nQuestions will be generated separately using Gemini.")

    except Exception as error:
        db.rollback()
        print(f"SEEDING FAILED: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_assessments()
