# backend/app/ml/adaptive_learning.py

"""
Adaptive learning engine.

Purpose:
    Skill gap
        ↓
    Weak concept
        ↓
    Personalized difficulty
        ↓
    Targeted practice
        ↓
    Assessment
        ↓
    Recalculate

The engine does NOT randomly select questions.
"""

DIFFICULTY_ORDER = [
    "beginner",
    "intermediate",
    "advanced",
]


# ============================================================
# CONCEPT MAP
# ============================================================

CONCEPT_CATALOG = {

    "SQL": [
        "SELECT and filtering",
        "JOINs",
        "GROUP BY and HAVING",
        "Subqueries",
        "Window functions",
    ],

    "Machine Learning": [
        "Regression",
        "Classification",
        "Feature engineering",
        "Model evaluation",
        "Clustering",
    ],

    "Data Structures": [
        "Arrays",
        "Linked Lists",
        "Stacks and Queues",
        "Trees",
        "Graphs",
    ],

    "Data Structures and Algorithms": [
        "Arrays and Hashing",
        "Linked Lists",
        "Trees and BST",
        "Graphs",
        "Dynamic Programming",
    ],

    "Python": [
        "Functions",
        "Collections",
        "OOP",
        "Exceptions",
        "File handling",
    ],

    "Java": [
        "OOP",
        "Collections",
        "Exception handling",
        "Generics",
        "Threads",
    ],

    "C++": [
        "STL",
        "Pointers and References",
        "OOP",
        "Recursion",
        "Algorithms",
    ],

    "JavaScript": [
        "Variables and scope",
        "Arrays and objects",
        "Functions",
        "Async JavaScript",
        "DOM",
    ],

    "React": [
        "Components",
        "Props and state",
        "Hooks",
        "Forms",
        "API integration",
    ],

    "FastAPI": [
        "Routes",
        "Pydantic validation",
        "Dependencies",
        "Authentication",
        "Database integration",
    ],

    "Git": [
        "Basic workflow",
        "Branches",
        "Merge and rebase",
        "Conflict resolution",
        "Remote repositories",
    ],

    "Linux": [
        "File system",
        "Permissions",
        "Processes",
        "Networking commands",
        "Shell scripting",
    ],

    "Statistics": [
        "Descriptive statistics",
        "Probability",
        "Distributions",
        "Correlation and covariance",
        "Hypothesis testing",
    ],

    "Pandas": [
        "DataFrames",
        "Filtering",
        "GroupBy",
        "Merge and join",
        "Missing data",
    ],

    "NumPy": [
        "Arrays",
        "Indexing",
        "Broadcasting",
        "Vectorization",
        "Linear algebra",
    ],

    "Power BI": [
        "Data cleaning",
        "Data model",
        "Relationships",
        "DAX",
        "Dashboards",
    ],

    "HTML": [
        "Semantic HTML",
        "Forms",
        "Tables",
        "Accessibility",
        "HTML structure",
    ],

    "CSS": [
        "Selectors",
        "Box model",
        "Flexbox",
        "Grid",
        "Responsive design",
    ],

    "Networking": [
        "OSI/TCP-IP",
        "IP addressing",
        "HTTP",
        "DNS",
        "Routing",
    ],

    "Cybersecurity Fundamentals": [
        "CIA triad",
        "Authentication",
        "Web security",
        "Threats",
        "Secure coding",
    ],

    "Figma": [
        "Auto layout",
        "Components",
        "Typography",
        "Design systems",
        "Prototyping",
    ],
}


# ============================================================
# TARGETED PRACTICE
# ============================================================

PRACTICE_CATALOG = {

    "SQL": [

        {
            "concept": "JOINs",
            "platform": "LeetCode",
            "id": 175,
            "title": "Combine Two Tables",
            "path": "/problems/combine-two-tables/",
            "difficulty": "beginner",
        },

        {
            "concept": "Subqueries",
            "platform": "LeetCode",
            "id": 176,
            "title": "Second Highest Salary",
            "path": "/problems/second-highest-salary/",
            "difficulty": "intermediate",
        },

        {
            "concept": "JOINs",
            "platform": "LeetCode",
            "id": 181,
            "title": "Employees Earning More Than Their Managers",
            "path": "/problems/employees-earning-more-than-their-managers/",
            "difficulty": "intermediate",
        },

        {
            "concept": "GROUP BY and HAVING",
            "platform": "LeetCode",
            "id": 182,
            "title": "Duplicate Emails",
            "path": "/problems/duplicate-emails/",
            "difficulty": "beginner",
        },

        {
            "concept": "Window functions",
            "platform": "LeetCode",
            "id": 185,
            "title": "Department Top Three Salaries",
            "path": "/problems/department-top-three-salaries/",
            "difficulty": "advanced",
        },
    ],

    "Data Structures": [

        {
            "concept": "Arrays",
            "platform": "LeetCode",
            "id": 1,
            "title": "Two Sum",
            "path": "/problems/two-sum/",
            "difficulty": "beginner",
        },

        {
            "concept": "Linked Lists",
            "platform": "LeetCode",
            "id": 206,
            "title": "Reverse Linked List",
            "path": "/problems/reverse-linked-list/",
            "difficulty": "beginner",
        },

        {
            "concept": "Trees",
            "platform": "LeetCode",
            "id": 102,
            "title": "Binary Tree Level Order Traversal",
            "path": "/problems/binary-tree-level-order-traversal/",
            "difficulty": "intermediate",
        },
    ],

    "Data Structures and Algorithms": [

        {
            "concept": "Arrays and Hashing",
            "platform": "LeetCode",
            "id": 1,
            "title": "Two Sum",
            "path": "/problems/two-sum/",
            "difficulty": "beginner",
        },

        {
            "concept": "Linked Lists",
            "platform": "LeetCode",
            "id": 206,
            "title": "Reverse Linked List",
            "path": "/problems/reverse-linked-list/",
            "difficulty": "beginner",
        },

        {
            "concept": "Trees and BST",
            "platform": "LeetCode",
            "id": 102,
            "title": "Binary Tree Level Order Traversal",
            "path": "/problems/binary-tree-level-order-traversal/",
            "difficulty": "intermediate",
        },
    ],
}


# ============================================================
# RESOURCE FALLBACKS
# ============================================================

RESOURCE_FALLBACKS = {

    "SQL": [
        {
            "provider": "W3Schools",
            "title": "SQL Tutorial",
        },
        {
            "provider": "GeeksforGeeks",
            "title": "SQL Tutorial",
        },
    ],

    "Machine Learning": [
        {
            "provider": "Google",
            "title": "Machine Learning Crash Course",
        },
        {
            "provider": "GeeksforGeeks",
            "title": "Machine Learning Tutorial",
        },
    ],

    "Git": [
        {
            "provider": "Git",
            "title": "Official Git Documentation",
        },
        {
            "provider": "GitHub",
            "title": "GitHub Skills",
        },
    ],

    "Linux": [
        {
            "provider": "Linux",
            "title": "Linux Command Line Documentation",
        },
        {
            "provider": "GeeksforGeeks",
            "title": "Linux Tutorial",
        },
    ],

    "Statistics": [
        {
            "provider": "GeeksforGeeks",
            "title": "Statistics Tutorial",
        },
        {
            "provider": "Khan Academy",
            "title": "Statistics and Probability",
        },
    ],

    "Power BI": [
        {
            "provider": "Microsoft",
            "title": "Power BI Learning",
        },
        {
            "provider": "Microsoft",
            "title": "Power BI Documentation",
        },
    ],
}


# ============================================================
# HELPERS
# ============================================================

def normalize_concept(value):

    return " ".join(
        str(value or "")
        .strip()
        .lower()
        .split()
    )


def proficiency_to_level(proficiency):

    try:
        value = float(proficiency or 0)
    except Exception:
        value = 0

    if value <= 2:
        return "beginner"

    if value <= 3.5:
        return "intermediate"

    return "advanced"


def difficulty_distance(a, b):

    try:
        return abs(
            DIFFICULTY_ORDER.index(a)
            - DIFFICULTY_ORDER.index(b)
        )
    except ValueError:
        return 0


# ============================================================
# SELECT PRACTICE
# ============================================================

def choose_practice(
    skill,
    weak_concepts,
    proficiency,
):

    items = list(
        PRACTICE_CATALOG.get(skill, [])
    )

    if not items:
        return []

    current_level = proficiency_to_level(
        proficiency
    )

    weak = {
        normalize_concept(x)
        for x in weak_concepts
    }

    def ranking(item):

        concept_match = (
            0
            if normalize_concept(
                item["concept"]
            ) in weak
            else 1
        )

        difficulty_match = difficulty_distance(
            item["difficulty"],
            current_level,
        )

        return (
            concept_match,
            difficulty_match,
        )

    items.sort(key=ranking)

    return items[:6]


# ============================================================
# BUILD PLAN
# ============================================================

def build_learning_plan(
    skill,
    proficiency,
    weak_concepts=None,
    assessment_state="unassessed",
):

    weak_concepts = weak_concepts or []

    if weak_concepts:

        concepts = weak_concepts[:3]

    else:

        concepts = (
            CONCEPT_CATALOG
            .get(skill, [])[:3]
        )

    practice = choose_practice(
        skill,
        concepts,
        proficiency,
    )

    resources = RESOURCE_FALLBACKS.get(
        skill,
        [],
    )

    return {

        "skill": skill,

        "current_level":
            proficiency_to_level(
                proficiency
            ),

        "assessment_state":
            assessment_state,

        "weak_concepts":
            concepts,

        "learning_resources":
            resources,

        "practice_problems":
            practice,

        "next_step":
            "Learn the weakest concept, "
            "solve the targeted practice "
            "problems, then take the skill assessment.",
    }