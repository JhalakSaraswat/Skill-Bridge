from typing import Dict, List


# ============================================================
# CONCEPT CATALOG
# ============================================================

CONCEPT_CATALOG = {

    "sql": {

        "name": "SQL",

        "concepts": [

            {
                "id": "sql_joins",
                "name": "JOINs",
                "keywords": [
                    "join",
                    "inner join",
                    "left join",
                    "right join"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 175,
                        "title": "Combine Two Tables",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/combine-two-tables/"
                    },
                    {
                        "id": 181,
                        "title": "Employees Earning More Than Their Managers",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/employees-earning-more-than-their-managers/"
                    },
                    {
                        "id": 183,
                        "title": "Customers Who Never Order",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/customers-who-never-order/"
                    }
                ]
            },

            {
                "id": "sql_group_by",
                "name": "GROUP BY and Aggregation",
                "keywords": [
                    "group by",
                    "having",
                    "count",
                    "sum",
                    "avg",
                    "aggregation"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 182,
                        "title": "Duplicate Emails",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/duplicate-emails/"
                    },
                    {
                        "id": 586,
                        "title": "Customer Placing the Largest Number of Orders",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/customer-placing-the-largest-number-of-orders/"
                    }
                ]
            },

            {
                "id": "sql_subqueries",
                "name": "Subqueries",
                "keywords": [
                    "subquery",
                    "nested query",
                    "correlated query"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 176,
                        "title": "Second Highest Salary",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/second-highest-salary/"
                    },
                    {
                        "id": 184,
                        "title": "Department Highest Salary",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/department-highest-salary/"
                    }
                ]
            },

            {
                "id": "sql_window",
                "name": "Window Functions",
                "keywords": [
                    "window function",
                    "row_number",
                    "rank",
                    "dense_rank",
                    "over",
                    "partition by"
                ],
                "difficulty": {
                    "beginner": "Medium",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 185,
                        "title": "Department Top Three Salaries",
                        "difficulty": "Hard",
                        "url":
                            "https://leetcode.com/problems/department-top-three-salaries/"
                    }
                ]
            }
        ]
    },


    # ========================================================
    # DSA
    # ========================================================

    "dsa": {

        "name": "Data Structures & Algorithms",

        "concepts": [

            {
                "id": "dsa_arrays",
                "name": "Arrays",
                "keywords": [
                    "array",
                    "two pointer",
                    "prefix sum"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 1,
                        "title": "Two Sum",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/two-sum/"
                    },
                    {
                        "id": 121,
                        "title": "Best Time to Buy and Sell Stock",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/"
                    }
                ]
            },

            {
                "id": "dsa_linked_list",
                "name": "Linked Lists",
                "keywords": [
                    "linked list",
                    "list",
                    "node"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 206,
                        "title": "Reverse Linked List",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/reverse-linked-list/"
                    },
                    {
                        "id": 92,
                        "title": "Reverse Linked List II",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/reverse-linked-list-ii/"
                    }
                ]
            },

            {
                "id": "dsa_trees",
                "name": "Trees",
                "keywords": [
                    "tree",
                    "binary tree",
                    "bst",
                    "traversal"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 102,
                        "title": "Binary Tree Level Order Traversal",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/binary-tree-level-order-traversal/"
                    },
                    {
                        "id": 104,
                        "title": "Maximum Depth of Binary Tree",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/maximum-depth-of-binary-tree/"
                    }
                ]
            },

            {
                "id": "dsa_graphs",
                "name": "Graphs",
                "keywords": [
                    "graph",
                    "bfs",
                    "dfs",
                    "connected components"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Hard"
                },
                "leetcode": [
                    {
                        "id": 200,
                        "title": "Number of Islands",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/number-of-islands/"
                    }
                ]
            }
        ]
    },


    # ========================================================
    # PYTHON
    # ========================================================

    "python": {

        "name": "Python",

        "concepts": [

            {
                "id": "python_basics",
                "name": "Python Basics",
                "keywords": [
                    "variables",
                    "loops",
                    "conditions",
                    "functions"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Easy",
                    "advanced": "Medium"
                },
                "leetcode": [
                    {
                        "id": 1,
                        "title": "Two Sum",
                        "difficulty": "Easy",
                        "url":
                            "https://leetcode.com/problems/two-sum/"
                    }
                ]
            },

            {
                "id": "python_data_structures",
                "name": "Python Data Structures",
                "keywords": [
                    "list",
                    "dictionary",
                    "set",
                    "tuple"
                ],
                "difficulty": {
                    "beginner": "Easy",
                    "intermediate": "Medium",
                    "advanced": "Medium"
                },
                "leetcode": [
                    {
                        "id": 49,
                        "title": "Group Anagrams",
                        "difficulty": "Medium",
                        "url":
                            "https://leetcode.com/problems/group-anagrams/"
                    }
                ]
            }
        ]
    }
}


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_skill(skill: str) -> str:

    if not skill:
        return ""

    value = skill.strip().lower()

    aliases = {

        "cpp": "dsa",
        "c++": "dsa",

        "data structures":
            "dsa",

        "algorithms":
            "dsa",

        "mysql":
            "sql",

        "postgresql":
            "sql",

        "postgres":
            "sql",

        "python programming":
            "python",
    }

    return aliases.get(
        value,
        value
    )


# ============================================================
# PROFICIENCY → LEVEL
# ============================================================

def proficiency_to_level(
    proficiency: float
) -> str:

    if proficiency < 2:
        return "beginner"

    if proficiency < 3.5:
        return "intermediate"

    return "advanced"


# ============================================================
# CONCEPT SCORE
# ============================================================

def calculate_concept_priority(
    concept: Dict,
    proficiency: float,
    opportunity_count: int
) -> float:

    # Lower proficiency = higher priority
    weakness_score = (
        max(
            0,
            5 - proficiency
        )
        * 10
    )

    opportunity_score = min(
        opportunity_count * 2,
        30
    )

    return round(
        weakness_score +
        opportunity_score,
        2
    )


# ============================================================
# GET CONCEPTS
# ============================================================

def get_skill_concepts(
    skill: str
) -> List[Dict]:

    normalized = normalize_skill(
        skill
    )

    skill_data = CONCEPT_CATALOG.get(
        normalized
    )

    if not skill_data:
        return []

    return skill_data["concepts"]


# ============================================================
# BUILD ADAPTIVE PRACTICE
# ============================================================

def build_adaptive_practice(
    skill: str,
    proficiency: float = 0,
    opportunity_count: int = 0,
    weak_concepts: List[str] = None
) -> Dict:

    weak_concepts = (
        weak_concepts or []
    )

    normalized = normalize_skill(
        skill
    )

    skill_data = CONCEPT_CATALOG.get(
        normalized
    )

    if not skill_data:

        return {
            "skill": skill,
            "normalized_skill":
                normalized,
            "level":
                proficiency_to_level(
                    proficiency
                ),
            "concepts": [],
            "practice": [],
            "message":
                "No adaptive practice "
                "catalog is available "
                "for this skill yet."
        }

    level = (
        proficiency_to_level(
            proficiency
        )
    )

    concept_results = []

    for concept in (
        skill_data["concepts"]
    ):

        explicit_weakness = (
            concept["id"]
            in weak_concepts
        )

        priority = (
            calculate_concept_priority(
                concept,
                proficiency,
                opportunity_count
            )
        )

        if explicit_weakness:
            priority += 50

        concept_results.append({

            "concept_id":
                concept["id"],

            "concept":
                concept["name"],

            "priority":
                round(
                    priority,
                    2
                ),

            "focus":
                (
                    "High Priority"
                    if priority >= 60
                    else
                    "Practice"
                ),

        })

    concept_results.sort(
        key=lambda item:
            item["priority"],
        reverse=True
    )

    practice = []

    for concept_result in (
        concept_results
    ):

        concept_id = (
            concept_result[
                "concept_id"
            ]
        )

        concept = next(
            (
                item
                for item
                in skill_data[
                    "concepts"
                ]
                if item["id"]
                == concept_id
            ),
            None
        )

        if not concept:
            continue

        for question in (
            concept["leetcode"]
        ):

            practice.append({

                "platform":
                    "LeetCode",

                "problem_id":
                    question["id"],

                "title":
                    question["title"],

                "difficulty":
                    question["difficulty"],

                "concept":
                    concept["name"],

                "concept_id":
                    concept["id"],

                "url":
                    question["url"],

                "reason":
                    (
                        f"Recommended because "
                        f"{concept['name']} "
                        f"is relevant to your "
                        f"{skill} skill gap."
                    ),
            })

    return {

        "skill":
            skill,

        "normalized_skill":
            normalized,

        "proficiency":
            round(
                proficiency,
                2
            ),

        "recommended_level":
            level,

        "concepts":
            concept_results,

        "priority_concept":
            (
                concept_results[0]
                if concept_results
                else None
            ),

        "practice":
            practice[:10],

        "adaptive":
            True,

        "selection_logic": (
            "Practice is selected "
            "from the missing skill's "
            "concept catalog and "
            "prioritized using "
            "proficiency, opportunity "
            "impact and weak-concept "
            "signals."
        ),
    }