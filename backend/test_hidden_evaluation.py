
from app.services.code_execution_service import (
    evaluate_code,
    CodeExecutionError
)

# Correct program: reads two integers and prints their sum.
student_code = """
a, b = map(int, input().split())
print(a + b)
"""

# The second test is hidden.
test_cases = [
    {
        "input": "10 20",
        "expected_output": "30",
    },
    {
        "input": "100 250",
        "expected_output": "350",
    },
]

try:
    result = evaluate_code(
        language="python",
        source_code=student_code,
        test_cases=test_cases,
        time_limit=5,
        checker="trim",
    )

    print("\n--- SkillBridge Hidden Test Evaluation ---")
    print("Overall verdict:", result["verdict"])
    print("Score:", result["score_percentage"], "%")
    print("Passed tests:", result["passed_tests"])
    print("Total tests:", result["total_tests"])

    print("\nIndividual test verdicts:")

    for index, test in enumerate(result["tests"], start=1):
        print(
            f"Test {index}: "
            f"{test['verdict']} | Hidden: {test['hidden']}"
        )

    if (
        result["verdict"] == "accepted"
        and result["passed_tests"] == 2
    ):
        print("\nSUCCESS: Hidden test evaluation works!")

    else:
        print("\nEvaluation did not pass. Check the results.")

except CodeExecutionError as error:
    print("Evaluation error:", error)

except Exception as error:
    print("Unexpected error:", error)
