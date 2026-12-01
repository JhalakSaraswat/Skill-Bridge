
import os
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv


load_dotenv()

BASE_URL = "https://api.onlinecompiler.io/api"

COMPILER_IDS = {
    "python": "python-3.14",
    "python3": "python-3.14",
    "c": "gcc-15",
    "cpp": "g++-15",
    "c++": "g++-15",
    "java": "openjdk-25",
    "javascript": "nodejs-24",
    "js": "nodejs-24",
}

MAX_TESTS_FREE = 8


class CodeExecutionError(Exception):
    """Raised when the external code execution service fails."""


def _get_api_key() -> str:
    api_key = os.getenv("ONLINECOMPILER_API_KEY")

    if not api_key:
        raise CodeExecutionError(
            "OnlineCompiler API key is missing. "
            "Check ONLINECOMPILER_API_KEY in backend/.env."
        )

    return api_key.strip()


def _get_compiler_id(language: str) -> str:
    if not language:
        raise CodeExecutionError("Programming language is required.")

    normalized = language.strip().lower()

    compiler_id = COMPILER_IDS.get(normalized)

    if not compiler_id:
        supported = "Python, C, C++, Java and JavaScript"
        raise CodeExecutionError(
            f"Unsupported language: {language}. "
            f"Supported languages: {supported}."
        )

    return compiler_id


def _post_to_onlinecompiler(
    endpoint: str,
    payload: Dict[str, Any],
    timeout: int = 65,
) -> Dict[str, Any]:

    headers = {
        "Authorization": _get_api_key(),
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            f"{BASE_URL}/{endpoint}/",
            headers=headers,
            json=payload,
            timeout=timeout,
        )

    except requests.Timeout as exc:
        raise CodeExecutionError(
            "Code execution service timed out. Please try again."
        ) from exc

    except requests.RequestException as exc:
        raise CodeExecutionError(
            "Could not connect to OnlineCompiler."
        ) from exc

    if response.status_code == 429:
        raise CodeExecutionError(
            "OnlineCompiler execution limit reached or service is busy. "
            "Please try again later."
        )

    if response.status_code in (401, 403):
        raise CodeExecutionError(
            "OnlineCompiler rejected the API request. "
            "Check your API key and account permissions."
        )

    if response.status_code != 200:
        raise CodeExecutionError(
            f"OnlineCompiler returned HTTP {response.status_code}: "
            f"{response.text[:500]}"
        )

    try:
        result = response.json()
    except ValueError as exc:
        raise CodeExecutionError(
            "OnlineCompiler returned an invalid response."
        ) from exc

    if not isinstance(result, dict):
        raise CodeExecutionError(
            "OnlineCompiler returned an unexpected response format."
        )

    if result.get("error") and "verdict" not in result:
        raise CodeExecutionError(str(result["error"])[:500])

    return result


def execute_code(
    language: str,
    source_code: str,
    stdin: str = "",
    time_limit: int = 5,
) -> Dict[str, Any]:
    """
    Execute code and return its visible output.

    Use this for the student's Run Code feature.
    This function does not evaluate hidden test cases.
    """

    if not source_code or not source_code.strip():
        raise CodeExecutionError("Source code cannot be empty.")

    if len(source_code.encode("utf-8")) > 100_000:
        raise CodeExecutionError("Source code exceeds the 100 KB limit.")

    if not isinstance(time_limit, (int, float)) or not 0 < time_limit <= 30:
        raise CodeExecutionError("Time limit must be between 0 and 30 seconds.")

    payload = {
        "compiler": _get_compiler_id(language),
        "code": source_code,
        "input": stdin or "",
        "time_limit": time_limit,
    }

    result = _post_to_onlinecompiler(
        endpoint="run-code-sync",
        payload=payload,
    )

    return {
        "status": result.get("status", "error"),
        "output": result.get("output", ""),
        "error": result.get("error", ""),
        "exit_code": result.get("exit_code"),
        "execution_time": result.get("time"),
        "memory": result.get("memory"),
        "accepted": (
            result.get("status") == "success"
            and result.get("exit_code") == 0
        ),
    }


def evaluate_code(
    language: str,
    source_code: str,
    test_cases: List[Dict[str, Any]],
    time_limit: int = 2,
    checker: str = "trim",
) -> Dict[str, Any]:
    """
    Evaluate code against hidden test cases.

    Inputs and expected outputs are never included in the returned
    test details. Every test is marked hidden at the provider.
    """

    if not source_code or not source_code.strip():
        raise CodeExecutionError("Source code cannot be empty.")

    if len(source_code.encode("utf-8")) > 100_000:
        raise CodeExecutionError("Source code exceeds the 100 KB limit.")

    if not isinstance(test_cases, list) or not test_cases:
        raise CodeExecutionError("At least one test case is required.")

    if len(test_cases) > MAX_TESTS_FREE:
        raise CodeExecutionError(
            f"The current Free plan supports up to "
            f"{MAX_TESTS_FREE} tests per request."
        )

    if not isinstance(time_limit, (int, float)) or not 0 < time_limit <= 30:
        raise CodeExecutionError("Time limit must be between 0 and 30 seconds.")

    allowed_checkers = {"trim", "exact", "tokens", "float", "rows"}

    if checker not in allowed_checkers:
        raise CodeExecutionError("Unsupported output checker.")

    provider_tests = []

    for index, case in enumerate(test_cases):
        if not isinstance(case, dict):
            raise CodeExecutionError(
                f"Test case {index + 1} has an invalid format."
            )

        if "expected_output" not in case:
            raise CodeExecutionError(
                f"Test case {index + 1} has no expected output."
            )

        test_input = case.get("input", "")
        expected_output = case.get("expected_output")

        if test_input is None:
            test_input = ""

        if not isinstance(test_input, str):
            raise CodeExecutionError(
                f"Test case {index + 1} input must be text."
            )

        if not isinstance(expected_output, str):
            raise CodeExecutionError(
                f"Test case {index + 1} expected output must be text."
            )

        provider_tests.append({
            "input": test_input,
            "expected_output": expected_output,
            "hidden": True,
            "weight": case.get("weight", 1),
        })

    payload = {
        "compiler": _get_compiler_id(language),
        "code": source_code,
        "tests": provider_tests,
        "time_limit": time_limit,
        "checker": checker,
        "scoring": "percent",
        "stop_on_failure": False,
    }

    result = _post_to_onlinecompiler(
        endpoint="run-tests",
        payload=payload,
    )

    provider_test_results = result.get("tests", [])

    # Return verdicts only. Never return test inputs, expected outputs,
    # or hidden-test program output to the student-facing application.
    safe_test_results = []

    for test in provider_test_results:
        safe_test_results.append({
            "verdict": test.get("verdict", "unknown"),
            "hidden": True,
        })

    verdict = result.get("verdict", "unknown")

    return {
        "status": (
            "completed" if verdict != "incomplete" else "incomplete"
        ),
        "verdict": verdict,
        "score_percentage": result.get("score", 0),
        "passed_tests": result.get("passed", 0),
        "total_tests": result.get("total", len(provider_tests)),
        "time_limit": result.get("time_limit", time_limit),
        "tests": safe_test_results,
        "feedback": (
            "All hidden test cases passed."
            if verdict == "accepted"
            else "Some test cases did not pass. Review your code and try again."
            if verdict != "incomplete"
            else "Evaluation was incomplete. Please try again."
        ),
    }
