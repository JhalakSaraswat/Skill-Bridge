from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.services.concept_gap_engine import (
    build_student_concept_gap_report,
)
from app.ml.adaptive_learning import (
    build_learning_plan,
)


# ============================================================
# PERSONALIZED ROADMAP ENGINE
# ============================================================
#
# STEP 8D
#
# Input:
#   Student concept-gap + priority report
#
# Output:
#   Personalized learning roadmap
#
# Roadmap flow:
#
#   Priority
#       ↓
#   Concept
#       ↓
#   Learn
#       ↓
#   Resource
#       ↓
#   Coding Practice
#       ↓
#   Mini Task
#       ↓
#   Project
#       ↓
#   Assessment
#       ↓
#   Reassessment
#       ↓
#   Recalculate
#
# Important:
#   No assessment data does NOT mean weak.
#
#   It means:
#       "assessment_required"
#
# ============================================================


# ------------------------------------------------------------
# MINI TASK CATALOG
# ------------------------------------------------------------

MINI_TASK_CATALOG = {

    "Python": {
        "default": (
            "Build a small Python program that uses "
            "functions, collections, input validation, "
            "and exception handling."
        ),
        "Strings": (
            "Build a text analyzer that counts words, "
            "characters, vowels, repeated words, and "
            "palindromes."
        ),
        "Control Flow and Loops": (
            "Build a menu-driven Python program using "
            "conditions, loops, input validation, and "
            "multiple operations."
        ),
        "Functions": (
            "Create a Python utility library containing "
            "at least five reusable functions."
        ),
        "Collections": (
            "Build a student-record program using lists, "
            "tuples, sets, and dictionaries."
        ),
        "OOP": (
            "Build a small library-management system using "
            "classes, objects, inheritance, and methods."
        ),
        "Exceptions": (
            "Build a validated user-input application that "
            "handles invalid values using custom exceptions."
        ),
        "File handling": (
            "Build a Python application that reads, updates, "
            "and writes student records to a file."
        ),
    },

    "SQL": {
        "default": (
            "Build a small relational database and write "
            "queries using filtering, joins, aggregation, "
            "subqueries, and window functions."
        ),
        "JOINs": (
            "Create two or more related tables and write "
            "INNER JOIN, LEFT JOIN, and multi-table JOIN "
            "queries."
        ),
        "GROUP BY and HAVING": (
            "Create a sales database and generate reports "
            "using GROUP BY, aggregate functions, and HAVING."
        ),
        "Subqueries": (
            "Write queries that use scalar, correlated, "
            "and nested subqueries."
        ),
        "Window functions": (
            "Create a ranking/reporting query using "
            "ROW_NUMBER, RANK, or window aggregates."
        ),
    },

    "Machine Learning": {
        "default": (
            "Build a small ML project containing data "
            "preprocessing, feature selection, model training, "
            "evaluation, and interpretation."
        ),
        "Regression": (
            "Train a regression model to predict a numerical "
            "target and evaluate it using appropriate metrics."
        ),
        "Classification": (
            "Build a classification model and compare its "
            "predictions using accuracy and classification metrics."
        ),
        "Feature engineering": (
            "Take a raw dataset and create meaningful features "
            "before training an ML model."
        ),
        "Model evaluation": (
            "Compare multiple ML models using appropriate "
            "validation and evaluation metrics."
        ),
        "Clustering": (
            "Apply clustering to a dataset and interpret "
            "the resulting groups."
        ),
    },

    "Data Structures": {
        "default": (
            "Build a small program that combines multiple "
            "data structures and demonstrates their operations."
        ),
        "Arrays": (
            "Implement array searching, insertion, deletion, "
            "and common algorithmic operations."
        ),
        "Linked Lists": (
            "Implement a linked-list based application with "
            "insertion, deletion, searching, and reversal."
        ),
        "Stacks and Queues": (
            "Build a real-world application using stacks "
            "and queues."
        ),
        "Trees": (
            "Implement a Binary Search Tree with insertion, "
            "search, traversal, and deletion."
        ),
        "Graphs": (
            "Build a graph representation and implement "
            "basic traversal algorithms."
        ),
    },

    "Data Structures and Algorithms": {
        "default": (
            "Build a problem-solving project demonstrating "
            "multiple core data structures and algorithms."
        ),
        "Arrays and Hashing": (
            "Solve a collection of array and hashing problems "
            "with increasing difficulty."
        ),
        "Linked Lists": (
            "Implement and test linked-list algorithms including "
            "reversal and merging."
        ),
        "Trees and BST": (
            "Build and test a Binary Search Tree with "
            "search, insertion, deletion, and traversal."
        ),
        "Graphs": (
            "Implement BFS and DFS on a graph and solve "
            "a practical graph problem."
        ),
        "Dynamic Programming": (
            "Solve a sequence of dynamic-programming problems "
            "starting from basic state-transition problems."
        ),
    },

    "Java": {
        "default": (
            "Build a Java application using OOP, collections, "
            "exception handling, and file/database interaction."
        ),
        "OOP": (
            "Build a Java application demonstrating "
            "encapsulation, inheritance, polymorphism, "
            "and abstraction."
        ),
        "Collections": (
            "Build an application that uses List, Set, Map, "
            "and appropriate collection algorithms."
        ),
        "Exception handling": (
            "Build a Java application with robust exception "
            "handling and validation."
        ),
        "Generics": (
            "Create reusable generic classes and methods "
            "for a small Java application."
        ),
        "Threads": (
            "Build a small Java application demonstrating "
            "multithreading and thread synchronization."
        ),
    },

    "C++": {
        "default": (
            "Build a C++ application that combines OOP, STL, "
            "algorithms, and appropriate data structures."
        ),
        "STL": (
            "Build a C++ program using vector, map, set, "
            "stack, queue, and STL algorithms."
        ),
        "Pointers and References": (
            "Build a C++ program that demonstrates safe "
            "pointer and reference usage."
        ),
        "OOP": (
            "Build a C++ application demonstrating the major "
            "OOP principles."
        ),
        "Recursion": (
            "Solve a set of recursive problems and then "
            "apply recursion to a practical problem."
        ),
        "Algorithms": (
            "Implement and compare multiple searching and "
            "sorting algorithms."
        ),
    },

    "JavaScript": {
        "default": (
            "Build a browser-based application using "
            "JavaScript, DOM manipulation, asynchronous "
            "operations, and API integration."
        ),
        "Variables and scope": (
            "Build a JavaScript program demonstrating "
            "scope, variables, functions, and closures."
        ),
        "Arrays and objects": (
            "Build a data-management application using "
            "arrays and objects."
        ),
        "Functions": (
            "Build a reusable JavaScript utility module."
        ),
        "Async JavaScript": (
            "Build an application that consumes an API "
            "using asynchronous JavaScript."
        ),
        "DOM": (
            "Build an interactive webpage using DOM events "
            "and dynamic rendering."
        ),
    },

    "React": {
        "default": (
            "Build a React application with reusable "
            "components, state management, forms, and API "
            "integration."
        ),
        "Components": (
            "Build a small React application using reusable "
            "functional components."
        ),
        "Props and state": (
            "Build an interactive React application using "
            "props and state."
        ),
        "Hooks": (
            "Build a React application using useState, "
            "useEffect, and appropriate custom hooks."
        ),
        "Forms": (
            "Build a validated React form with controlled inputs."
        ),
        "API integration": (
            "Build a React frontend that consumes a REST API "
            "and handles loading and error states."
        ),
    },

    "FastAPI": {
        "default": (
            "Build a REST API using FastAPI with validation, "
            "authentication, database integration, and "
            "error handling."
        ),
        "Routes": (
            "Build CRUD REST endpoints using FastAPI."
        ),
        "Pydantic validation": (
            "Create request and response models with strong "
            "validation using Pydantic."
        ),
        "Dependencies": (
            "Build FastAPI endpoints using dependency injection "
            "for authentication and database access."
        ),
        "Authentication": (
            "Implement authenticated API endpoints with "
            "token-based access control."
        ),
        "Database integration": (
            "Connect FastAPI to a relational database and "
            "implement CRUD operations."
        ),
    },

    "Git": {
        "default": (
            "Create a Git-based workflow for a software project "
            "including branches, commits, pull requests, and "
            "conflict resolution."
        ),
        "Basic workflow": (
            "Create a repository and practice add, commit, "
            "status, log, and push operations."
        ),
        "Branches": (
            "Create feature branches and merge completed work "
            "into the main development branch."
        ),
        "Merge and rebase": (
            "Practice merging and rebasing feature branches "
            "while maintaining a clean history."
        ),
        "Conflict resolution": (
            "Create and resolve a realistic Git merge conflict."
        ),
        "Remote repositories": (
            "Create a remote repository and collaborate using "
            "branches and pull requests."
        ),
    },
}


# ------------------------------------------------------------
# PROJECT CATALOG
# ------------------------------------------------------------

PROJECT_CATALOG = {

    "Python": (
        "Build a Python-based data or automation application "
        "that demonstrates the concepts identified in your "
        "skill-gap analysis."
    ),

    "SQL": (
        "Build a Student Performance Analytics database with "
        "multiple related tables, queries, reports, and "
        "performance analysis."
    ),

    "Machine Learning": (
        "Build an end-to-end machine-learning project with "
        "data preprocessing, model comparison, evaluation, "
        "and a usable prediction interface."
    ),

    "Data Structures": (
        "Build a Data Structures visualizer or management "
        "application demonstrating multiple core structures."
    ),

    "Data Structures and Algorithms": (
        "Build an algorithmic problem-solving project that "
        "demonstrates multiple data structures and algorithms."
    ),

    "Java": (
        "Build a Java application using OOP, collections, "
        "exception handling, and persistent data."
    ),

    "C++": (
        "Build a C++ application that demonstrates STL, "
        "OOP, algorithms, and efficient data structures."
    ),

    "JavaScript": (
        "Build an interactive JavaScript web application "
        "that consumes an external or backend API."
    ),

    "React": (
        "Build a production-style React dashboard with "
        "components, state, forms, and API integration."
    ),

    "FastAPI": (
        "Build a complete FastAPI backend with authentication, "
        "database CRUD, validation, and REST endpoints."
    ),

    "Git": (
        "Use Git throughout a complete software project and "
        "demonstrate branching, collaboration, and release workflow."
    ),
}


# ------------------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------------------


def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _get_mini_task(
    skill: str,
    concept: str,
) -> str:

    skill_tasks = MINI_TASK_CATALOG.get(
        skill,
        {},
    )

    return skill_tasks.get(
        concept,
        skill_tasks.get(
            "default",
            (
                f"Complete a practical mini task "
                f"that applies {concept} in {skill}."
            ),
        ),
    )


def _get_project(
    skill: str,
) -> str:

    return PROJECT_CATALOG.get(
        skill,
        (
            f"Build a portfolio project that "
            f"demonstrates your {skill} skills."
        ),
    )


def _build_learning_stage(
    skill: Dict[str, Any],
) -> Dict[str, Any]:

    skill_name = skill["skill"]

    concepts = skill.get(
        "concepts",
        [],
    )

    priority_concepts = [
        concept
        for concept in concepts
        if concept.get(
            "needs_practice",
            False,
        )
    ]

    priority_concepts = sorted(
        priority_concepts,
        key=lambda item: (
            -_safe_float(
                item.get(
                    "priority_score",
                    0,
                )
            ),
            _safe_float(
                item.get(
                    "mastery",
                    0,
                )
            ),
        ),
    )

    # If assessment exists but no concept is weak,
    # use the first concept as reinforcement.
    if not priority_concepts and concepts:

        priority_concepts = concepts[:1]

    # If assessment does not exist,
    # use generic learning concepts from the
    # adaptive learning catalog through build_learning_plan.
    if not priority_concepts:

        learning_plan = build_learning_plan(
            skill_name,
            skill.get(
                "current_proficiency",
                0,
            ),
            weak_concepts=[],
            assessment_state=(
                "unassessed"
                if not skill.get(
                    "assessment_data_available",
                    False,
                )
                else "assessed"
            ),
        )

        concepts_for_learning = (
            learning_plan.get(
                "weak_concepts",
                [],
            )
        )

    else:

        concepts_for_learning = [
            item["concept"]
            for item in priority_concepts[:3]
        ]

        learning_plan = build_learning_plan(
            skill_name,
            skill.get(
                "current_proficiency",
                0,
            ),
            weak_concepts=concepts_for_learning,
            assessment_state=(
                "assessed"
                if skill.get(
                    "assessment_data_available",
                    False,
                )
                else "unassessed"
            ),
        )

    return {
        "skill": skill_name,

        "skill_priority": {
            "score": skill.get(
                "priority_score",
                0,
            ),
            "level": skill.get(
                "priority",
                "low",
            ),
        },

        "assessment_state": (
            "assessed"
            if skill.get(
                "assessment_data_available",
                False,
            )
            else "assessment_required"
        ),

        "current_proficiency": skill.get(
            "current_proficiency",
            0,
        ),

        "required_proficiency": skill.get(
            "required_proficiency",
            0,
        ),

        "skill_gap": skill.get(
            "skill_gap",
            0,
        ),

        "concepts": priority_concepts[:5],

        "learning_resources": learning_plan.get(
            "learning_resources",
            [],
        ),

        "coding_practice": learning_plan.get(
            "practice_problems",
            [],
        ),
    }


def _build_concept_action(
    skill_name: str,
    concept: Dict[str, Any],
) -> Dict[str, Any]:

    concept_name = concept.get(
        "concept",
        "Core concept",
    )

    mastery = _safe_float(
        concept.get(
            "mastery",
            0,
        )
    )

    required_mastery = _safe_float(
        concept.get(
            "required_mastery",
            0,
        )
    )

    return {
        "concept": concept_name,

        "topic": concept.get(
            "topic",
        ),

        "subtopic": concept.get(
            "subtopic",
        ),

        "mastery": mastery,

        "required_mastery": (
            required_mastery
        ),

        "gap": concept.get(
            "gap",
            0,
        ),

        "priority_score": concept.get(
            "priority_score",
            0,
        ),

        "priority": concept.get(
            "priority",
            "low",
        ),

        "status": concept.get(
            "status",
            "unknown",
        ),

        "actions": [
            f"Learn {concept_name}",
            (
                f"Study the recommended "
                f"resources for {concept_name}"
            ),
            (
                f"Complete targeted coding practice "
                f"for {concept_name}"
            ),
            (
                f"Complete a mini task using "
                f"{concept_name}"
            ),
        ],

        "mini_task": _get_mini_task(
            skill_name,
            concept_name,
        ),
    }


def _build_skill_roadmap_item(
    skill: Dict[str, Any],
) -> Dict[str, Any]:

    skill_name = skill["skill"]

    assessment_available = skill.get(
        "assessment_data_available",
        False,
    )

    concept_actions = []

    for concept in skill.get(
        "concepts",
        [],
    )[:3]:

        concept_actions.append(
            _build_concept_action(
                skill_name,
                concept,
            )
        )

    # --------------------------------------------------------
    # If no assessment exists:
    # don't pretend concepts are weak.
    # --------------------------------------------------------

    if not assessment_available:

        diagnostic_step = {
            "type": "assessment",
            "status": "required",
            "title": (
                f"Take a diagnostic assessment "
                f"for {skill_name}"
            ),
            "reason": (
                "Concept-level mastery cannot be "
                "determined yet because assessment "
                "evidence is unavailable."
            ),
            "next_action": (
                "Complete the assessment so the "
                "roadmap can identify exact concept gaps."
            ),
        }

    else:

        diagnostic_step = {
            "type": "assessment",
            "status": "next",
            "title": (
                f"Reassess {skill_name}"
            ),
            "reason": (
                "Measure improvement after completing "
                "the targeted learning and practice."
            ),
            "next_action": (
                "Take the skill assessment again."
            ),
        }

    return {
        "skill_id": skill["skill_id"],

        "skill": skill_name,

        "status": skill.get(
            "status",
            "unknown",
        ),

        "priority": {
            "score": skill.get(
                "priority_score",
                0,
            ),
            "level": skill.get(
                "priority",
                "low",
            ),
        },

        "current_proficiency": skill.get(
            "current_proficiency",
            0,
        ),

        "required_proficiency": skill.get(
            "required_proficiency",
            0,
        ),

        "skill_gap": skill.get(
            "skill_gap",
            0,
        ),

        "opportunities_affected": skill.get(
            "opportunities_affected",
            0,
        ),

        "mandatory_opportunities_affected": (
            skill.get(
                "mandatory_opportunities_affected",
                0,
            )
        ),

        "assessment_state": (
            "available"
            if assessment_available
            else "required"
        ),

        "concept_gap_count": len(
            [
                concept
                for concept in skill.get(
                    "concepts",
                    [],
                )
                if concept.get(
                    "needs_practice",
                    False,
                )
            ]
        ),

        "concept_actions": concept_actions,

        "learning": _build_learning_stage(
            skill
        ),

        "project": {
            "title": (
                f"{skill_name} Portfolio Project"
            ),
            "description": _get_project(
                skill_name
            ),
        },

        "assessment": diagnostic_step,

        "reassessment": {
            "status": "future",
            "action": (
                "Recalculate concept mastery "
                "after the assessment."
            ),
        },
    }


# ============================================================
# BUILD PERSONALIZED ROADMAP
# ============================================================


def build_personalized_roadmap(
    db: Session,
    student_id: int,
) -> Dict[str, Any]:

    report = build_student_concept_gap_report(
        db,
        student_id,
    )

    skills = report.get(
        "skills",
        [],
    )

    # --------------------------------------------------------
    # Only include actionable skills.
    #
    # Critical/high/medium priorities first.
    # Low-priority skills are kept only if there are
    # not enough actionable items.
    # --------------------------------------------------------

    actionable_skills = [
        skill
        for skill in skills
        if skill.get(
            "priority",
            "low",
        )
        in {
            "critical",
            "high",
            "medium",
        }
        or skill.get(
            "status"
        )
        == "no_assessment_data"
    ]

    actionable_skills.sort(
        key=lambda item: (
            -_safe_float(
                item.get(
                    "priority_score",
                    0,
                )
            ),
            item.get(
                "skill",
                "",
            ),
        )
    )

    # --------------------------------------------------------
    # Build roadmap stages.
    # --------------------------------------------------------

    roadmap = []

    phase = 1

    for skill in actionable_skills[:8]:

        roadmap.append({
            "phase": phase,

            "title": (
                f"Improve {skill['skill']}"
            ),

            "status": (
                "active"
                if phase == 1
                else "next"
            ),

            "goal": (
                f"Close the highest-impact "
                f"learning gaps in {skill['skill']}."
            ),

            "skill": _build_skill_roadmap_item(
                skill
            ),
        })

        phase += 1

    # --------------------------------------------------------
    # If no skills exist.
    # --------------------------------------------------------

    if not roadmap:

        roadmap.append({
            "phase": 1,
            "title": "Build Your Foundation",
            "status": "active",
            "goal": (
                "Add skills and complete assessments "
                "so SkillBridge can generate a "
                "personalized roadmap."
            ),
            "actions": [
                "Complete your student profile",
                "Add your current skills",
                "Take skill assessments",
                "Complete your first project",
            ],
        })

    # --------------------------------------------------------
    # Final continuous-learning phase.
    # --------------------------------------------------------

    roadmap.append({
        "phase": len(roadmap) + 1,

        "title": "Reassess and Recalculate",

        "status": "future",

        "goal": (
            "Update the roadmap using your latest "
            "skills, assessment performance, "
            "projects, and opportunity requirements."
        ),

        "actions": [
            "Complete the recommended learning",
            "Solve the targeted coding practice",
            "Complete the mini task",
            "Complete the project",
            "Take the assessment",
            "Reassess concept mastery",
            "Recalculate your roadmap",
        ],
    })

    # --------------------------------------------------------
    # Top next actions
    # --------------------------------------------------------

    next_actions = []

    for skill in actionable_skills[:5]:

        skill_name = skill["skill"]

        if not skill.get(
            "assessment_data_available",
            False,
        ):

            next_actions.append({
                "skill": skill_name,
                "priority": skill.get(
                    "priority",
                    "medium",
                ),
                "priority_score": skill.get(
                    "priority_score",
                    0,
                ),
                "action": (
                    f"Take the diagnostic "
                    f"assessment for {skill_name}."
                ),
            })

            continue

        weak_concepts = [
            concept
            for concept in skill.get(
                "concepts",
                [],
            )
            if concept.get(
                "needs_practice",
                False,
            )
        ]

        if weak_concepts:

            top_concept = weak_concepts[0]

            next_actions.append({
                "skill": skill_name,
                "concept": top_concept[
                    "concept"
                ],
                "priority": top_concept.get(
                    "priority",
                    "high",
                ),
                "priority_score": top_concept.get(
                    "priority_score",
                    0,
                ),
                "action": (
                    f"Learn and practice "
                    f"{top_concept['concept']} "
                    f"in {skill_name}."
                ),
            })

        else:

            next_actions.append({
                "skill": skill_name,
                "priority": skill.get(
                    "priority",
                    "medium",
                ),
                "priority_score": skill.get(
                    "priority_score",
                    0,
                ),
                "action": (
                    f"Strengthen {skill_name} "
                    "and complete its reassessment."
                ),
            })

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    return {
        "student_id": student_id,

        "roadmap_version": "8D",

        "personalization": {
            "based_on": [
                "student skill profile",
                "opportunity requirements",
                "assessment performance",
                "concept mastery",
                "skill priority",
            ],
            "adaptive": True,
        },

        "summary": {
            "total_skills_analyzed": report.get(
                "total_skills_analyzed",
                0,
            ),
            "skills_with_concept_gaps": report.get(
                "skills_with_concept_gaps",
                0,
            ),
            "skills_without_assessment_data": (
                report.get(
                    "skills_without_assessment_data",
                    0,
                )
            ),
            "concept_gap_count": report.get(
                "concept_gap_count",
                0,
            ),
            "critical_concept_count": report.get(
                "critical_concept_count",
                0,
            ),
            "critical_skill_count": report.get(
                "critical_skill_count",
                0,
            ),
            "high_priority_skill_count": (
                report.get(
                    "high_priority_skill_count",
                    0,
                )
            ),
        },

        "next_actions": next_actions,

        "roadmap": roadmap,
    }