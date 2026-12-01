
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ONLINECOMPILER_API_KEY")

if not API_KEY:
    raise SystemExit("ERROR: API key not found in backend/.env")

url = "https://api.onlinecompiler.io/api/run-code-sync/"

headers = {
    "Authorization": API_KEY,
    "Content-Type": "application/json"
}

payload = {
    "compiler": "python-3.14",
    "code": 'print("SkillBridge connection successful")',
    "input": "",
    "time_limit": 5
}

try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=40
    )

    print("HTTP Status:", response.status_code)

    if response.status_code == 200:
        result = response.json()

        print("Execution status:", result.get("status"))
        print("Output:", result.get("output"))
        print("Error:", result.get("error"))
        print("Exit code:", result.get("exit_code"))

        if (
            result.get("status") == "success"
            and result.get("exit_code") == 0
            and "SkillBridge connection successful" in result.get("output", "")
        ):
            print("\nSUCCESS: OnlineCompiler is connected!")
        else:
            print("\nExecution returned an error. Check the output above.")

    else:
        print("API response:", response.text[:1000])

except requests.exceptions.RequestException as error:
    print("Connection failed:", str(error))
