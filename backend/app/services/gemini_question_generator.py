import os
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


# ============================================================
# 1. MCQ QUESTION SCHEMAS
# ============================================================

class GeneratedQuestion(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    correct_option: Literal[
        "A",
        "B",
        "C",
        "D",
    ]

    explanation: str

    topic: str
    subtopic: str


class QuestionBatch(BaseModel):
    questions: list[GeneratedQuestion]


# ============================================================
# 2. CODING / DEBUGGING QUESTION SCHEMAS
# ============================================================

class GeneratedTestCase(BaseModel):
    input: str
    expected_output: str


class GeneratedCodingQuestion(BaseModel):
    question_text: str

    question_type: Literal[
        "coding",
        "debugging",
    ]

    difficulty_level: Literal[
        "basic",
        "intermediate",
        "advanced",
    ]

    programming_language: str

    topic: str
    subtopic: str

    starter_code: str

    sample_input: str
    sample_output: str

    explanation: str

    test_cases: list[
        GeneratedTestCase
    ] = Field(
        min_length=3,
        max_length=20,
    )


class CodingQuestionBatch(BaseModel):
    questions: list[
        GeneratedCodingQuestion
    ]


# ============================================================
# 3. GEMINI CLIENT
# ============================================================

def get_gemini_client():
    """
    Create the Gemini client using GEMINI_API_KEY
    from backend/.env.
    """

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:

        raise RuntimeError(
            "GEMINI_API_KEY is missing. "
            "Add it to backend/.env."
        )

    return genai.Client(
        api_key=api_key
    )


def get_gemini_model():
    """
    Get Gemini model from environment.

    If GEMINI_MODEL is not configured,
    use gemini-2.5-flash.
    """

    return os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash",
    )


# ============================================================
# 4. VALIDATE GENERATED MCQs
# ============================================================

def validate_mcq_batch(
    batch: QuestionBatch,
    count: int,
) -> list[GeneratedQuestion]:

    # --------------------------------------------------------
    # Exact number check
    # --------------------------------------------------------

    if len(batch.questions) != count:

        raise RuntimeError(
            f"Gemini generated "
            f"{len(batch.questions)} questions, "
            f"but {count} were requested."
        )

    seen = set()

    for question in batch.questions:

        # ----------------------------------------------------
        # Question text
        # ----------------------------------------------------

        text = (
            question.question_text.strip()
        )

        if len(text) < 10:

            raise ValueError(
                "A generated question "
                "is too short."
            )

        # ----------------------------------------------------
        # Options
        # ----------------------------------------------------

        options = [
            question.option_a.strip(),
            question.option_b.strip(),
            question.option_c.strip(),
            question.option_d.strip(),
        ]

        if any(
            not option
            for option in options
        ):

            raise ValueError(
                "A generated question "
                "has an empty option."
            )

        # ----------------------------------------------------
        # Duplicate options
        # ----------------------------------------------------

        normalized_options = {
            option.casefold()
            for option in options
        }

        if len(normalized_options) != 4:

            raise ValueError(
                "A generated question "
                "contains duplicate options."
            )

        # ----------------------------------------------------
        # Explanation
        # ----------------------------------------------------

        if not (
            question.explanation.strip()
        ):

            raise ValueError(
                "A question is missing "
                "its explanation."
            )

        # ----------------------------------------------------
        # Topic
        # ----------------------------------------------------

        if not question.topic.strip():

            raise ValueError(
                "A question is missing "
                "its topic."
            )

        # ----------------------------------------------------
        # Subtopic
        # ----------------------------------------------------

        if not question.subtopic.strip():

            raise ValueError(
                "A question is missing "
                "its subtopic."
            )

        # ----------------------------------------------------
        # Duplicate question detection
        # ----------------------------------------------------

        normalized = (
            " ".join(
                text.casefold().split()
            )
        )

        if normalized in seen:

            raise ValueError(
                "Gemini generated "
                "duplicate questions."
            )

        seen.add(normalized)

    return batch.questions


# ============================================================
# 5. GENERATE MCQ QUESTIONS
# ============================================================

def generate_questions(
    assessment_title: str,
    assessment_description: str,
    skill_name: str,
    difficulty: str,
    count: int,
    existing_questions: list[str],
) -> list[GeneratedQuestion]:

    if count <= 0:
        return []

    if difficulty not in [
        "basic",
        "intermediate",
        "advanced",
    ]:

        raise ValueError(
            "Invalid difficulty level."
        )

    client = get_gemini_client()

    model_name = get_gemini_model()

    # --------------------------------------------------------
    # Existing questions are supplied to Gemini so it can
    # avoid generating duplicates.
    # --------------------------------------------------------

    existing_text = "\n".join(
        f"- {question}"
        for question in existing_questions[:100]
    )

    prompt = f"""
You are an expert university examiner
and technical assessment designer.

Generate EXACTLY {count} original
multiple-choice questions.

==================================================
ASSESSMENT INFORMATION
==================================================

Assessment:
{assessment_title}

Skill:
{skill_name}

Description:
{assessment_description or "No description provided."}

Difficulty:
{difficulty}

==================================================
QUESTION REQUIREMENTS
==================================================

1. Generate exactly {count} questions.

2. Every question must be directly relevant
   to the skill "{skill_name}".

3. Questions must match the requested
   difficulty level:
   
   BASIC:
   - fundamentals
   - definitions
   - simple reasoning
   - simple code understanding

   INTERMEDIATE:
   - application
   - debugging reasoning
   - moderate code/query interpretation
   - multi-step reasoning

   ADVANCED:
   - deeper reasoning
   - optimization
   - edge cases
   - complex code/query interpretation

4. Every question must have exactly
   four distinct options.

5. Only ONE option may be correct.

6. correct_option must be exactly:
   A, B, C, or D.

7. Provide a concise but useful explanation
   of the correct answer.

8. Provide a meaningful topic.

9. Provide a meaningful subtopic.

10. Do not create ambiguous questions.

11. Do not use:
    - "All of the above"
    - "None of the above"
    - multiple correct answers

12. Do not ask questions that depend on
    information not provided in the question.

13. If the skill is a programming skill,
    include some code-reading or
    code-output reasoning questions where
    appropriate.

14. If the skill is SQL or DBMS,
    generate SQL/database-specific questions.

15. If the skill is Statistics,
    include conceptual and numerical
    reasoning where appropriate.

16. If the skill is Git,
    include realistic Git workflow
    and troubleshooting scenarios.

17. If the skill is Linux,
    include command-line and
    troubleshooting scenarios.

18. If the skill is Cybersecurity,
    include practical security scenarios.

19. Do NOT repeat any existing question.

20. Return structured JSON only.

==================================================
EXISTING QUESTIONS
==================================================

{existing_text or "None"}

==================================================
IMPORTANT
==================================================

Do not generate questions outside
the requested skill.

Do not generate generic questions
just to fill the requested count.

Every question must be useful for
measuring the student's actual skill level.
"""

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=QuestionBatch,
            temperature=0.7,
        ),
    )

    if not response.text:

        raise RuntimeError(
            "Gemini returned an empty MCQ response."
        )

    batch = (
        QuestionBatch.model_validate_json(
            response.text
        )
    )

    return validate_mcq_batch(
        batch,
        count,
    )


# ============================================================
# 6. VALIDATE CODING / DEBUGGING QUESTIONS
# ============================================================

def validate_coding_batch(
    batch: CodingQuestionBatch,
    count: int,
    difficulty: str,
    programming_language: str,
    question_type: str,
) -> list[GeneratedCodingQuestion]:

    # --------------------------------------------------------
    # Exact count
    # --------------------------------------------------------

    if len(batch.questions) != count:

        raise RuntimeError(
            f"Gemini generated "
            f"{len(batch.questions)} questions, "
            f"but {count} were requested."
        )

    seen = set()

    for question in batch.questions:

        # ----------------------------------------------------
        # Question type
        # ----------------------------------------------------

        if (
            question.question_type
            != question_type
        ):

            raise ValueError(
                "Gemini returned an incorrect "
                "question type."
            )

        # ----------------------------------------------------
        # Difficulty
        # ----------------------------------------------------

        if (
            question.difficulty_level
            != difficulty
        ):

            raise ValueError(
                "Gemini returned an incorrect "
                "difficulty."
            )

        # ----------------------------------------------------
        # Programming language
        # ----------------------------------------------------

        if (
            question.programming_language
            .casefold()
            != programming_language.casefold()
        ):

            raise ValueError(
                "Gemini returned an incorrect "
                "programming language."
            )

        # ----------------------------------------------------
        # Question statement
        # ----------------------------------------------------

        if (
            len(
                question.question_text.strip()
            )
            < 20
        ):

            raise ValueError(
                "Coding/debugging question "
                "statement is too short."
            )

        # ----------------------------------------------------
        # Topic
        # ----------------------------------------------------

        if not question.topic.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing its topic."
            )

        # ----------------------------------------------------
        # Subtopic
        # ----------------------------------------------------

        if not question.subtopic.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing its subtopic."
            )

        # ----------------------------------------------------
        # Starter code
        # ----------------------------------------------------

        if not question.starter_code.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing starter code."
            )

        # ----------------------------------------------------
        # Sample input
        # ----------------------------------------------------

        if not question.sample_input.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing sample input."
            )

        # ----------------------------------------------------
        # Sample output
        # ----------------------------------------------------

        if not question.sample_output.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing sample output."
            )

        # ----------------------------------------------------
        # Explanation
        # ----------------------------------------------------

        if not question.explanation.strip():

            raise ValueError(
                "Coding/debugging question "
                "is missing explanation."
            )

        # ----------------------------------------------------
        # Test cases
        # ----------------------------------------------------

        if len(question.test_cases) < 3:

            raise ValueError(
                "At least three test cases "
                "are required."
            )

        for test_case in question.test_cases:

            if not (
                test_case.input.strip()
            ):

                raise ValueError(
                    "A test case has "
                    "empty input."
                )

            if not (
                test_case.expected_output.strip()
            ):

                raise ValueError(
                    "A test case has "
                    "empty expected output."
                )

        # ----------------------------------------------------
        # Duplicate question detection
        # ----------------------------------------------------

        normalized = (
            " ".join(
                question.question_text
                .casefold()
                .split()
            )
        )

        if normalized in seen:

            raise ValueError(
                "Gemini generated "
                "duplicate coding/debugging "
                "questions."
            )

        seen.add(normalized)

    return batch.questions


# ============================================================
# 7. GENERATE CODING / DEBUGGING QUESTIONS
# ============================================================

def generate_coding_questions(
    assessment_title: str,
    assessment_description: str,
    skill_name: str,
    difficulty: str,
    count: int,
    programming_language: str,
    question_type: Literal[
        "coding",
        "debugging",
    ] = "coding",
    existing_questions: list[str] | None = None,
) -> list[GeneratedCodingQuestion]:

    # --------------------------------------------------------
    # Basic validation
    # --------------------------------------------------------

    if count <= 0:
        return []

    if difficulty not in [
        "basic",
        "intermediate",
        "advanced",
    ]:

        raise ValueError(
            "Invalid difficulty level."
        )

    if question_type not in [
        "coding",
        "debugging",
    ]:

        raise ValueError(
            "Invalid coding question type."
        )

    # --------------------------------------------------------
    # Supported languages
    # --------------------------------------------------------

    allowed_languages = {
        "python",
        "cpp",
        "c++",
        "java",
        "javascript",
        "js",
        "sql",
    }

    language_key = (
        programming_language
        .strip()
        .lower()
    )

    if language_key not in allowed_languages:

        raise ValueError(
            "Supported languages are "
            "Python, C++, Java, "
            "JavaScript and SQL."
        )

    language_names = {
        "python": "Python",
        "cpp": "C++",
        "c++": "C++",
        "java": "Java",
        "javascript": "JavaScript",
        "js": "JavaScript",
        "sql": "SQL",
    }

    language = (
        language_names[language_key]
    )

    client = get_gemini_client()

    model_name = get_gemini_model()

    # --------------------------------------------------------
    # Existing questions
    # --------------------------------------------------------

    existing_text = "\n".join(
        f"- {question}"
        for question in (
            existing_questions or []
        )[:100]
    )

    # ========================================================
    # SQL
    # ========================================================

    if language == "SQL":

        if question_type == "coding":

            task_description = """
Create SQL query-writing problems.

The student must write a SQL query
to solve the requested problem.

IMPORTANT:

- Use SQLite-compatible SQL.
- Do NOT use MySQL-only syntax.
- Do NOT use PostgreSQL-only syntax.
- Do NOT use external databases.
- Do NOT use network access.
- Do NOT use stored procedures.
- Do NOT use filesystem access.

The question must provide:

1. Database schema.
2. Table descriptions.
3. Task description.
4. Required result.
5. Starter SQL query.
6. Sample input/setup SQL.
7. Sample expected output.
8. At least three hidden test cases.

Each test case input must contain
a complete SQLite-compatible database
setup script.

The expected output must be deterministic
and suitable for comparison.

Use realistic SQL concepts such as:

- SELECT
- WHERE
- JOIN
- GROUP BY
- HAVING
- ORDER BY
- subqueries
- aggregate functions
- CASE
- CTEs
- window functions
- NULL handling
- duplicate handling
- ranking
- filtering

Use concepts appropriate to
the requested difficulty.
"""

        else:

            task_description = """
Create SQL debugging problems.

The student must identify and fix
a genuine SQL query bug.

The starter SQL must intentionally
contain an error in logic.

Possible bugs include:

- incorrect JOIN condition
- missing JOIN condition
- incorrect WHERE filter
- incorrect GROUP BY
- incorrect HAVING
- incorrect aggregate function
- NULL handling problem
- duplicate rows
- incorrect subquery
- incorrect window function
- incorrect ordering
- incorrect filtering

IMPORTANT:

- Use SQLite-compatible SQL.
- The database setup must be valid.
- Only the query should contain the bug.
- Do not make the database schema invalid.
- Do not require changing the database.
- Do not use external databases.

The student must fix the SQL query.

Provide:

1. Database schema.
2. Intended behavior.
3. Buggy SQL.
4. Sample setup SQL.
5. Expected output.
6. At least three hidden test cases.
"""

    # ========================================================
    # NORMAL PROGRAMMING LANGUAGES
    # ========================================================

    elif question_type == "coding":

        task_description = f"""
Create a programming problem in {language}.

The student must write a complete solution.

Include:

1. Clear problem statement.
2. Input description.
3. Output description.
4. Constraints.
5. Starter code.
6. Sample input.
7. Sample output.
8. At least three hidden test cases.
9. Edge cases.

The starter code must be
valid and compilable/runnable.

Do not include the final solution
inside the starter code.

The problem should test the student's
actual {skill_name} ability.
"""

    # ========================================================
    # DEBUGGING
    # ========================================================

    else:

        task_description = f"""
Create a debugging problem in {language}.

The student must fix intentionally
incorrect code.

IMPORTANT:

The starter code MUST contain
a genuine programming bug.

The bug can involve:

- incorrect condition
- off-by-one error
- wrong loop boundary
- incorrect variable
- incorrect data structure operation
- incorrect algorithm
- incorrect return value
- incorrect exception handling
- incorrect type handling
- incorrect SQL logic if applicable

The code must still be close enough
to correct that a student can debug it.

Include:

1. Intended behavior.
2. Problem description.
3. Buggy starter code.
4. Input description.
5. Output description.
6. Sample input.
7. Expected output.
8. At least three hidden test cases.

Do NOT provide the fixed code
in the question.
"""

    # ========================================================
    # FINAL GEMINI PROMPT
    # ========================================================

    prompt = f"""
You are an expert university
programming assessment examiner.

Generate EXACTLY {count}
original {question_type} questions.

==================================================
ASSESSMENT
==================================================

Assessment:
{assessment_title}

Skill:
{skill_name}

Description:
{assessment_description or "No description provided."}

Question type:
{question_type}

Difficulty:
{difficulty}

Programming language:
{language}

==================================================
TASK
==================================================

{task_description}

==================================================
STRICT REQUIREMENTS
==================================================

1. Generate exactly {count} questions.

2. Every question must use
   ONLY the requested language.

3. Every question must match
   the requested difficulty.

4. Every question must test
   the requested skill.

5. Do not generate generic filler
   questions.

6. Do not repeat existing questions.

7. Every question must have:
   - topic
   - subtopic
   - explanation
   - starter_code
   - sample_input
   - sample_output
   - at least 3 test cases

8. Hidden test cases must cover
   meaningful edge cases.

9. Test cases must have
   deterministic expected outputs.

10. Do not use:
    - API keys
    - network access
    - external APIs
    - filesystem access
    - random output
    - time-dependent output

11. For programming questions,
    starter code must be valid.

12. For debugging questions,
    starter code must intentionally
    contain a genuine bug.

13. For debugging questions,
    do not reveal the corrected code.

14. For SQL:
    use SQLite-compatible syntax only.

15. For SQL:
    test cases must contain valid
    database setup scripts.

16. For SQL:
    expected outputs must be deterministic.

17. Return structured JSON only.

==================================================
EXISTING QUESTIONS
==================================================

{existing_text or "None"}

==================================================
FINAL QUALITY CHECK
==================================================

Before returning the JSON,
internally verify:

- exact question count
- correct language
- correct question type
- correct difficulty
- no duplicates
- valid starter code
- valid sample input
- valid sample output
- at least 3 test cases
- deterministic outputs
- realistic difficulty
- skill relevance
"""

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CodingQuestionBatch,
            temperature=0.5,
        ),
    )

    if not response.text:

        raise RuntimeError(
            "Gemini returned an empty "
            "coding/debugging response."
        )

    batch = (
        CodingQuestionBatch.model_validate_json(
            response.text
        )
    )

    return validate_coding_batch(
        batch=batch,
        count=count,
        difficulty=difficulty,
        programming_language=language,
        question_type=question_type,
    )