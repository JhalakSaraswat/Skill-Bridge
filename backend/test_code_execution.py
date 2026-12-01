import asyncio
from app.services.code_execution_service import execute_code, evaluate_code


async def main():
    print("Testing Python execution...")

    result = await execute_code(
        language="python",
        source_code="print(10 + 20)"
    )

    print("Status:", result["status"])
    print("Output:", result["stdout"])

    print("\nTesting hidden test cases...")

    evaluation = await evaluate_code(
        language="python",
        source_code="n = int(input())\nprint(n * 2)",
        test_cases=[
            {"input": "5", "expected_output": "10"},
            {"input": "10", "expected_output": "20"},
            {"input": "7", "expected_output": "14"}
        ]
    )

    print("Passed:", evaluation["passed_tests"])
    print("Total:", evaluation["total_tests"])
    print("Score:", evaluation["score_percentage"])


asyncio.run(main())