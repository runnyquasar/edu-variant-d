"""
Клиент команды D: вызывает A (GET /courses/{courseCode}/intake) при первом запуске цепочки.
TODO: реализуйте HTTP-клиент для вызова сервиса A.
URL сервиса A передаётся через NEIGHBOR_URL.
"""
import os
import json
import sys
import httpx

NEIGHBOR_URL = os.environ.get("NEIGHBOR_URL", "")
TIMEOUT = 3


def call_intake(course_code, trace_id):
    # TODO: реализуйте вызов GET {NEIGHBOR_URL}/courses/{courseCode}/intake
    print("TODO: implement call to catalog service", file=sys.stderr)
    return {"error": "not implemented"}


if __name__ == "__main__":
    input_data = json.loads(sys.stdin.read())
    result = call_intake(
        course_code=input_data.get("courseCode", "SYS-API"),
        trace_id=input_data.get("traceId", "trace-001"),
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
