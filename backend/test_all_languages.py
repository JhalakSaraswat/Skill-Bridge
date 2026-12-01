
from app.services.code_execution_service import (
    execute_code,
    CodeExecutionError
)

tests = {
    "Python": ("python", 'print("Hello SkillBridge")'),
    "C": ("c", '#include <stdio.h>\nint main(){printf("Hello SkillBridge");return 0;}'),
    "C++": ("cpp", '#include <iostream>\nusing namespace std;\nint main(){cout << "Hello SkillBridge";return 0;}'),
    "Java": ("java", 'public class Main { public static void main(String[] args) { System.out.print("Hello SkillBridge"); } }'),
    "JavaScript": ("javascript", 'console.log("Hello SkillBridge");')
}

for name, (language, code) in tests.items():
    print(f"\nTesting {name}...")

    try:
        result = execute_code(
            language=language,
            source_code=code
        )

        print("Status:", result["status"])
        print("Output:", result["output"])
        print("Exit code:", result["exit_code"])

        if (
            result["accepted"]
            and "Hello SkillBridge" in result["output"]
        ):
            print(f"{name}: PASSED")
        else:
            print(f"{name}: FAILED")

    except CodeExecutionError as error:
        print(f"{name}: ERROR - {error}")
    except Exception as error:
        print(f"{name}: UNEXPECTED ERROR - {error}")
