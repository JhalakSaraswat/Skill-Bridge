from typing import Dict, List, Any

from app.ml.adaptive_practice import (
    build_adaptive_practice,
)


# ============================================================
# RESOURCE CATALOG
# ============================================================

RESOURCE_CATALOG: Dict[str, Dict[str, Any]] = {

    # --------------------------------------------------------
    # PYTHON
    # --------------------------------------------------------

    "python": {
        "resources": [
            {
                "title": "Python Tutorial - W3Schools",
                "type": "course",
                "url": "https://www.w3schools.com/python/",
                "provider": "W3Schools",
            },
            {
                "title": "Python Programming - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/python/python-programming-language-tutorial/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # DSA
    # --------------------------------------------------------

    "dsa": {
        "resources": [
            {
                "title": "Data Structures and Algorithms - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/dsa/dsa-tutorial/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    "data structures and algorithms": {
        "resources": [
            {
                "title": "Data Structures and Algorithms - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/dsa/dsa-tutorial/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    "data structures & algorithms": {
        "resources": [
            {
                "title": "Data Structures and Algorithms - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/dsa/dsa-tutorial/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # SQL
    # --------------------------------------------------------

    "sql": {
        "resources": [
            {
                "title": "SQL Tutorial - W3Schools",
                "type": "course",
                "url": "https://www.w3schools.com/sql/",
                "provider": "W3Schools",
            },
            {
                "title": "SQL Tutorial - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/sql/sql-tutorial/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # JAVA
    # --------------------------------------------------------

    "java": {
        "resources": [
            {
                "title": "Java Programming - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/java/java/",
                "provider": "GeeksforGeeks",
            },
            {
                "title": "Java Tutorial - W3Schools",
                "type": "course",
                "url": "https://www.w3schools.com/java/",
                "provider": "W3Schools",
            },
        ],
    },

    # --------------------------------------------------------
    # C++
    # --------------------------------------------------------

    "c++": {
        "resources": [
            {
                "title": "C++ Programming - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/cpp/c-plus-plus/",
                "provider": "GeeksforGeeks",
            },
            {
                "title": "C++ Tutorial - W3Schools",
                "type": "course",
                "url": "https://www.w3schools.com/cpp/",
                "provider": "W3Schools",
            },
        ],
    },

    # --------------------------------------------------------
    # FASTAPI
    # --------------------------------------------------------

    "fastapi": {
        "resources": [
            {
                "title": "FastAPI Official Tutorial",
                "type": "documentation",
                "url": "https://fastapi.tiangolo.com/tutorial/",
                "provider": "FastAPI",
            },
        ],
    },

    # --------------------------------------------------------
    # REST API
    # --------------------------------------------------------

    "rest api": {
        "resources": [
            {
                "title": "HTTP and APIs - MDN",
                "type": "documentation",
                "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP",
                "provider": "MDN",
            },
        ],
    },

    # --------------------------------------------------------
    # MACHINE LEARNING
    # --------------------------------------------------------

    "machine learning": {
        "resources": [
            {
                "title": "Machine Learning Crash Course",
                "type": "course",
                "url": "https://developers.google.com/machine-learning/crash-course",
                "provider": "Google",
            },
            {
                "title": "Machine Learning Tutorial - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/machine-learning/machine-learning/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # STATISTICS
    # --------------------------------------------------------

    "statistics": {
        "resources": [
            {
                "title": "Statistics and Probability",
                "type": "course",
                "url": "https://www.khanacademy.org/math/statistics-probability",
                "provider": "Khan Academy",
            },
            {
                "title": "Statistics Tutorial",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/statistics/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # GIT
    # --------------------------------------------------------

    "git": {
        "resources": [
            {
                "title": "Git Documentation",
                "type": "documentation",
                "url": "https://git-scm.com/doc",
                "provider": "Git",
            },
            {
                "title": "GitHub Skills",
                "type": "practice",
                "url": "https://skills.github.com/",
                "provider": "GitHub",
            },
        ],
    },

    # --------------------------------------------------------
    # LINUX
    # --------------------------------------------------------

    "linux": {
        "resources": [
            {
                "title": "Linux Command Line Basics",
                "type": "course",
                "url": "https://ubuntu.com/tutorials/command-line-for-beginners",
                "provider": "Ubuntu",
            },
            {
                "title": "Linux Documentation",
                "type": "documentation",
                "url": "https://docs.kernel.org/",
                "provider": "Linux Kernel",
            },
        ],
    },

    # --------------------------------------------------------
    # POWER BI
    # --------------------------------------------------------

    "power bi": {
        "resources": [
            {
                "title": "Power BI Learning",
                "type": "course",
                "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/",
                "provider": "Microsoft Learn",
            },
            {
                "title": "Power BI Documentation",
                "type": "documentation",
                "url": "https://learn.microsoft.com/en-us/power-bi/",
                "provider": "Microsoft",
            },
        ],
    },

    # --------------------------------------------------------
    # DBMS
    # --------------------------------------------------------

    "dbms": {
        "resources": [
            {
                "title": "Database System Concepts",
                "type": "reference",
                "url": "https://db-book.com/",
                "provider": "Database System Concepts",
            },
            {
                "title": "DBMS Tutorial",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/dbms/",
                "provider": "GeeksforGeeks",
            },
        ],
    },

    # --------------------------------------------------------
    # DOCKER
    # --------------------------------------------------------

    "docker": {
        "resources": [
            {
                "title": "Docker Get Started",
                "type": "documentation",
                "url": "https://docs.docker.com/get-started/",
                "provider": "Docker",
            },
        ],
    },

    # --------------------------------------------------------
    # HTML
    # --------------------------------------------------------

    "html": {
        "resources": [
            {
                "title": "HTML - MDN",
                "type": "documentation",
                "url": "https://developer.mozilla.org/en-US/docs/Web/HTML",
                "provider": "MDN",
            },
        ],
    },

    # --------------------------------------------------------
    # CSS
    # --------------------------------------------------------

    "css": {
        "resources": [
            {
                "title": "CSS - MDN",
                "type": "documentation",
                "url": "https://developer.mozilla.org/en-US/docs/Web/CSS",
                "provider": "MDN",
            },
        ],
    },

    # --------------------------------------------------------
    # JAVASCRIPT
    # --------------------------------------------------------

    "javascript": {
        "resources": [
            {
                "title": "JavaScript Guide - MDN",
                "type": "documentation",
                "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
                "provider": "MDN",
            },
            {
                "title": "JavaScript Tutorial - W3Schools",
                "type": "course",
                "url": "https://www.w3schools.com/js/",
                "provider": "W3Schools",
            },
        ],
    },

    # --------------------------------------------------------
    # REACT
    # --------------------------------------------------------

    "react": {
        "resources": [
            {
                "title": "React Official Learn",
                "type": "course",
                "url": "https://react.dev/learn",
                "provider": "React",
            },
        ],
    },

    # --------------------------------------------------------
    # PANDAS
    # --------------------------------------------------------

    "pandas": {
        "resources": [
            {
                "title": "Pandas Getting Started",
                "type": "documentation",
                "url": "https://pandas.pydata.org/docs/getting_started/intro_tutorials/",
                "provider": "Pandas",
            },
        ],
    },

    # --------------------------------------------------------
    # NUMPY
    # --------------------------------------------------------

    "numpy": {
        "resources": [
            {
                "title": "NumPy Quickstart",
                "type": "documentation",
                "url": "https://numpy.org/doc/stable/user/quickstart.html",
                "provider": "NumPy",
            },
        ],
    },

    # --------------------------------------------------------
    # CYBERSECURITY
    # --------------------------------------------------------

    "cybersecurity": {
        "resources": [
            {
                "title": "OWASP Top 10",
                "type": "documentation",
                "url": "https://owasp.org/www-project-top-ten/",
                "provider": "OWASP",
            },
            {
                "title": "TryHackMe",
                "type": "practice",
                "url": "https://tryhackme.com/",
                "provider": "TryHackMe",
            },
        ],
    },

    # --------------------------------------------------------
    # AWS
    # --------------------------------------------------------

    "aws": {
        "resources": [
            {
                "title": "AWS Skill Builder",
                "type": "course",
                "url": "https://skillbuilder.aws/",
                "provider": "AWS",
            },
        ],
    },

    # --------------------------------------------------------
    # DATA SCIENCE
    # --------------------------------------------------------

    "data science": {
        "resources": [
            {
                "title": "Data Science Tutorial - GeeksforGeeks",
                "type": "course",
                "url": "https://www.geeksforgeeks.org/data-science/data-science-for-beginners/",
                "provider": "GeeksforGeeks",
            },
        ],
    },
}


# ============================================================
# PRACTICAL TASK CATALOG
# ============================================================

PRACTICAL_TASK_CATALOG: Dict[str, List[Dict[str, Any]]] = {

    # --------------------------------------------------------
    # STATISTICS
    # --------------------------------------------------------

    "statistics": [
        {
            "title": "Descriptive Statistics Analysis",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Calculate mean, median, mode, variance, "
                "standard deviation and range for a dataset."
            ),
        },
        {
            "title": "Correlation Analysis",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Analyze covariance and correlation between "
                "two variables and interpret the result."
            ),
        },
        {
            "title": "Probability Simulation",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Use a simulation to estimate probability and "
                "compare the result with theoretical probability."
            ),
        },
    ],

    # --------------------------------------------------------
    # MACHINE LEARNING
    # --------------------------------------------------------

    "machine learning": [
        {
            "title": "Data Preprocessing Task",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Handle missing values, categorical data, "
                "duplicates and feature scaling."
            ),
        },
        {
            "title": "Regression Model Comparison",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Train Linear Regression and Polynomial Regression "
                "and compare their performance using regression metrics."
            ),
        },
        {
            "title": "Classification Model Comparison",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Compare Logistic Regression, KNN, Decision Tree "
                "and Random Forest using accuracy, precision, recall and F1."
            ),
        },
        {
            "title": "Clustering Analysis",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Apply K-Means clustering, use the Elbow Method "
                "and interpret the resulting student groups."
            ),
        },
    ],

    # --------------------------------------------------------
    # GIT
    # --------------------------------------------------------

    "git": [
        {
            "title": "Git Basic Workflow",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Create a repository, add files, commit changes "
                "and push the project to a remote repository."
            ),
        },
        {
            "title": "Branching and Merging",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Create feature branches, make changes and merge "
                "them into the main branch."
            ),
        },
        {
            "title": "Conflict Resolution",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Create a controlled merge conflict and resolve it "
                "using Git."
            ),
        },
    ],

    # --------------------------------------------------------
    # LINUX
    # --------------------------------------------------------

    "linux": [
        {
            "title": "Linux File Management",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Create, move, copy, rename and delete files "
                "and directories using Linux commands."
            ),
        },
        {
            "title": "Permissions and Ownership",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Practice chmod, chown and file permission management."
            ),
        },
        {
            "title": "Process and System Monitoring",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Inspect running processes, resource usage "
                "and system information using Linux commands."
            ),
        },
    ],

    # --------------------------------------------------------
    # POWER BI
    # --------------------------------------------------------

    "power bi": [
        {
            "title": "Build a Basic Dashboard",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Import a dataset, clean the data and create "
                "basic charts and KPI cards."
            ),
        },
        {
            "title": "Interactive Sales Dashboard",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Create an interactive dashboard using filters, "
                "slicers, measures and multiple visualizations."
            ),
        },
        {
            "title": "Business Analytics Dashboard",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Create a decision-oriented dashboard with KPIs, "
                "trend analysis, segmentation and business insights."
            ),
        },
    ],

    # --------------------------------------------------------
    # DBMS
    # --------------------------------------------------------

    "dbms": [
        {
            "title": "Design a Relational Schema",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Convert a real-world scenario into tables, "
                "primary keys, foreign keys and relationships."
            ),
        },
        {
            "title": "Normalization Exercise",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Normalize an unstructured dataset through "
                "1NF, 2NF and 3NF."
            ),
        },
        {
            "title": "Transaction and Concurrency Analysis",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Analyze transactions, locking, isolation levels "
                "and concurrency problems."
            ),
        },
    ],

    # --------------------------------------------------------
    # REACT
    # --------------------------------------------------------

    "react": [
        {
            "title": "Build a Component-Based UI",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Create reusable React components and pass data "
                "using props."
            ),
        },
        {
            "title": "State and API Integration",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Build a React page that manages state and "
                "fetches data from an API."
            ),
        },
        {
            "title": "Build a Complete React Dashboard",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Build a responsive dashboard using reusable "
                "components, routing, state management and API integration."
            ),
        },
    ],

    # --------------------------------------------------------
    # FASTAPI
    # --------------------------------------------------------

    "fastapi": [
        {
            "title": "Build a CRUD API",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Create GET, POST, PUT and DELETE endpoints "
                "using FastAPI."
            ),
        },
        {
            "title": "Add Validation and Authentication",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Use Pydantic validation and implement "
                "authentication for API endpoints."
            ),
        },
        {
            "title": "Build a Database-Backed API",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Connect FastAPI to a database and build "
                "a complete CRUD service."
            ),
        },
    ],

    # --------------------------------------------------------
    # JAVASCRIPT
    # --------------------------------------------------------

    "javascript": [
        {
            "title": "Build an Interactive Form",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Create a form with validation and dynamic "
                "DOM updates using JavaScript."
            ),
        },
        {
            "title": "Async API Data Fetching",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Fetch data from an API using async/await "
                "and display loading and error states."
            ),
        },
        {
            "title": "Build a Browser-Based Application",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Build a complete interactive application "
                "using JavaScript, DOM manipulation and APIs."
            ),
        },
    ],

    # --------------------------------------------------------
    # PYTHON
    # --------------------------------------------------------

    "python": [
        {
            "title": "Python Data Processing Task",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Read structured data, process it using Python "
                "and generate a useful summary."
            ),
        },
        {
            "title": "Build a Python Utility",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Build a small Python utility using functions, "
                "file handling, exceptions and modular code."
            ),
        },
        {
            "title": "Build a Python Application",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Build a complete Python application using "
                "OOP, file/database handling and error handling."
            ),
        },
    ],

    # --------------------------------------------------------
    # JAVA
    # --------------------------------------------------------

    "java": [
        {
            "title": "Java OOP Application",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Build a small application using classes, objects, "
                "constructors and encapsulation."
            ),
        },
        {
            "title": "Java Collections Task",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Use List, Set and Map collections to solve "
                "a practical data-processing problem."
            ),
        },
        {
            "title": "Java Database Application",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Build a Java application connected to a database "
                "using JDBC."
            ),
        },
    ],

    # --------------------------------------------------------
    # C++
    # --------------------------------------------------------

    "c++": [
        {
            "title": "STL Practice Application",
            "type": "practical_task",
            "difficulty": "beginner",
            "description": (
                "Use vectors, maps, sets and algorithms "
                "to solve a practical data-processing task."
            ),
        },
        {
            "title": "OOP-Based C++ Application",
            "type": "practical_task",
            "difficulty": "intermediate",
            "description": (
                "Build an application using classes, inheritance, "
                "polymorphism and encapsulation."
            ),
        },
        {
            "title": "Algorithmic C++ Project",
            "type": "practical_task",
            "difficulty": "advanced",
            "description": (
                "Build a small application that uses appropriate "
                "data structures and algorithms."
            ),
        },
    ],
}


# ============================================================
# SKILL ALIASES
# ============================================================

SKILL_ALIASES = {
    "cpp": "c++",
    "c plus plus": "c++",

    "mysql": "sql",
    "postgresql": "sql",
    "postgres": "sql",

    "ml": "machine learning",
    "machine-learning": "machine learning",

    "reactjs": "react",
    "react.js": "react",

    "js": "javascript",

    "nodejs": "node",

    "powerbi": "power bi",
    "power-bi": "power bi",

    "db": "dbms",
    "database management system": "dbms",

    "data structures": "dsa",
    "data structures & algorithms": "dsa",
    "data structures and algorithms": "dsa",

    "statistics and probability": "statistics",
}


# ============================================================
# NORMALIZE SKILL
# ============================================================

def normalize_skill(skill_name: str) -> str:

    value = str(skill_name or "").strip().lower()

    value = " ".join(value.split())

    return SKILL_ALIASES.get(
        value,
        value
    )


# ============================================================
# GET LEARNING RESOURCES
# ============================================================

def get_resources_for_skill(
    skill_name: str
) -> List[Dict[str, Any]]:

    normalized = normalize_skill(
        skill_name
    )

    entry = RESOURCE_CATALOG.get(
        normalized,
        {}
    )

    return list(
        entry.get("resources", [])
    )


# ============================================================
# GET PRACTICAL TASKS
# ============================================================

def get_practical_tasks_for_skill(
    skill_name: str,
    proficiency: float = 0,
    weak_concepts: List[str] | None = None,
) -> List[Dict[str, Any]]:

    normalized = normalize_skill(
        skill_name
    )

    tasks = PRACTICAL_TASK_CATALOG.get(
        normalized,
        []
    )

    if not tasks:
        return []

    try:
        level = float(
            proficiency or 0
        )

    except (TypeError, ValueError):
        level = 0.0

    # --------------------------------------------------------
    # Adaptive difficulty
    # --------------------------------------------------------

    if level < 2:
        preferred_difficulties = {
            "beginner"
        }

    elif level < 3:
        preferred_difficulties = {
            "beginner",
            "intermediate"
        }

    elif level < 4:
        preferred_difficulties = {
            "intermediate",
            "advanced"
        }

    else:
        preferred_difficulties = {
            "advanced"
        }

    selected = [
        task
        for task in tasks
        if task.get("difficulty")
        in preferred_difficulties
    ]

    # --------------------------------------------------------
    # Fallback
    # --------------------------------------------------------

    if not selected:
        selected = list(tasks)

    # --------------------------------------------------------
    # Weak concept awareness
    #
    # We preserve the weak concepts in the response so the
    # roadmap layer can explain why the tasks were selected.
    # --------------------------------------------------------

    weak_concepts = weak_concepts or []

    result = []

    for task in selected[:3]:

        item = dict(task)

        item["recommended_for"] = (
            weak_concepts[:3]
            if weak_concepts
            else []
        )

        result.append(
            item
        )

    return result


# ============================================================
# RECOMMENDED DIFFICULTY
# ============================================================

def recommended_difficulty(
    proficiency: float
) -> str:

    try:
        level = float(
            proficiency
        )

    except (TypeError, ValueError):

        level = 0.0

    if level < 2:
        return "easy"

    if level < 3:
        return "easy_medium"

    if level < 4:
        return "medium"

    return "medium_hard"


# ============================================================
# ADAPTIVE PRACTICE
# ============================================================

def get_personalized_practice(
    skill_name: str,
    proficiency: float = 0,
    opportunity_count: int = 0,
    weak_concepts: List[str] | None = None,
) -> Dict[str, Any]:

    normalized = normalize_skill(
        skill_name
    )

    adaptive = build_adaptive_practice(

        # IMPORTANT:
        # build_adaptive_practice() expects "skill",
        # not "skill_name".
        skill=normalized,

        proficiency=proficiency,

        opportunity_count=opportunity_count,

        weak_concepts=weak_concepts or [],
    )

    return adaptive


# ============================================================
# COMPLETE LEARNING PLAN
# ============================================================

def build_skill_learning_plan(
    skill_name: str,
    proficiency: float = 0,
    opportunity_count: int = 0,
    estimated_impact: float = 0,
    weak_concepts: List[str] | None = None,
) -> Dict[str, Any]:

    normalized = normalize_skill(
        skill_name
    )

    # --------------------------------------------------------
    # Learning resources
    # --------------------------------------------------------

    resources = get_resources_for_skill(
        normalized
    )

    # --------------------------------------------------------
    # Adaptive coding / problem practice
    # --------------------------------------------------------

    adaptive_practice = get_personalized_practice(

        skill_name=normalized,

        proficiency=proficiency,

        opportunity_count=opportunity_count,

        weak_concepts=weak_concepts,
    )

    practice_items = adaptive_practice.get(
        "practice_problems",
        []
    )

    # --------------------------------------------------------
    # Non-coding practical tasks
    # --------------------------------------------------------

    practical_tasks = get_practical_tasks_for_skill(

        skill_name=normalized,

        proficiency=proficiency,

        weak_concepts=weak_concepts,
    )

    # --------------------------------------------------------
    # Final learning plan
    # --------------------------------------------------------

    return {

        "skill": skill_name,

        "normalized_skill": normalized,

        "current_proficiency": round(
            float(proficiency or 0),
            2
        ),

        "opportunities_affected": int(
            opportunity_count or 0
        ),

        "estimated_impact": round(
            float(estimated_impact or 0),
            1
        ),

        "estimated_impact_note":
            "Estimate only. It is not a guarantee of selection or placement.",

        "recommended_difficulty":
            recommended_difficulty(
                proficiency
            ),

        # ----------------------------------------------------
        # Learning resources
        # ----------------------------------------------------

        "resources":
            resources,

        "learning_resources":
            resources,

        # ----------------------------------------------------
        # Adaptive practice
        # ----------------------------------------------------

        "adaptive_practice":
            adaptive_practice,

        # ----------------------------------------------------
        # Coding practice
        # ----------------------------------------------------

        "practice_problems":
            practice_items,

        "coding_practice":
            practice_items,

        "practice_source":
            (
                "concept_adaptive_engine"
                if adaptive_practice.get("supported")
                else "skill_fallback"
            ),

        # ----------------------------------------------------
        # Non-coding practical tasks
        # ----------------------------------------------------

        "practical_tasks":
            practical_tasks,
    }