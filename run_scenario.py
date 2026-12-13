"""
Оркестратор: D → A → B → C → D
"""
import os
import json
import uuid
import httpx
import time
from datetime import datetime, timezone

CATALOG_URL = os.environ.get("CATALOG_URL", "http://localhost:8081")
ELIGIBILITY_URL = os.environ.get("ELIGIBILITY_URL", "http://localhost:8082")
APPLICATIONS_URL = os.environ.get("APPLICATIONS_URL", "http://localhost:8083")
CONFIRMATIONS_URL = os.environ.get("CONFIRMATIONS_URL", "http://localhost:8084")
TIMEOUT = 3


def run_scenario(course_code: str, learner_id: str, case: str = "happy"):
    trace_id = f"trace-{uuid.uuid4().hex[:8]}"
    headers = {"X-Trace-Id": trace_id, "Content-Type": "application/json"}
    trace = [{"traceId": trace_id, "case": case, "startedAt": datetime.now(timezone.utc).isoformat()}]

    # Шаг 1: D → A (GET /courses/{courseCode}/intake)
    try:
        start = time.time()
        resp = httpx.get(f"{CATALOG_URL}/courses/{course_code}/intake", headers=headers, timeout=TIMEOUT)
        duration_ms = int((time.time() - start) * 1000)
        trace.append({"step": 1, "from": "D", "to": "A", "method": "GET", "url": f"/courses/{course_code}/intake",
                       "status": resp.status_code, "body": resp.json() if resp.text else None, "durationMs": duration_ms})
        if resp.status_code != 200:
            trace.append({"error": f"Step 1 failed: HTTP {resp.status_code}", "stopped_at": 1})
            return trace
        data_a = resp.json()
    except httpx.TimeoutException:
        trace.append({"step": 1, "from": "D", "to": "A", "error": "TIMEOUT", "stopped_at": 1})
        return trace
    except Exception as e:
        trace.append({"step": 1, "from": "D", "to": "A", "error": str(e), "stopped_at": 1})
        return trace

    # Шаг 2: A → B (POST /eligibility-checks)
    try:
        start = time.time()
        body_b = {"learnerId": learner_id, "courseId": data_a["courseId"], "cohortId": data_a["cohortId"]}
        resp = httpx.post(f"{ELIGIBILITY_URL}/eligibility-checks", json=body_b, headers=headers, timeout=TIMEOUT)
        duration_ms = int((time.time() - start) * 1000)
        trace.append({"step": 2, "from": "A", "to": "B", "method": "POST", "url": "/eligibility-checks",
                       "request": body_b, "status": resp.status_code, "body": resp.json() if resp.text else None, "durationMs": duration_ms})
        if resp.status_code != 200:
            trace.append({"error": f"Step 2 failed: HTTP {resp.status_code}", "stopped_at": 2})
            return trace
        data_b = resp.json()
    except httpx.TimeoutException:
        trace.append({"step": 2, "from": "A", "to": "B", "error": "TIMEOUT", "stopped_at": 2})
        return trace
    except Exception as e:
        trace.append({"step": 2, "from": "A", "to": "B", "error": str(e), "stopped_at": 2})
        return trace

    if data_b.get("decision") == "DENIED":
        trace.append({"note": "Chain stopped — eligibility DENIED", "stopped_at": 2})
        return trace

    # Шаг 3: B → C (POST /applications)
    try:
        start = time.time()
        body_c = {
            "learnerId": learner_id,
            "courseId": data_a["courseId"],
            "cohortId": data_a["cohortId"],
            "decision": data_b["decision"],
            "eligibilityId": data_b.get("eligibilityId"),
        }
        resp = httpx.post(f"{APPLICATIONS_URL}/applications", json=body_c, headers=headers, timeout=TIMEOUT)
        duration_ms = int((time.time() - start) * 1000)
        trace.append({"step": 3, "from": "B", "to": "C", "method": "POST", "url": "/applications",
                       "request": body_c, "status": resp.status_code, "body": resp.json() if resp.text else None, "durationMs": duration_ms})
        if resp.status_code != 201:
            trace.append({"error": f"Step 3 failed: HTTP {resp.status_code}", "stopped_at": 3})
            return trace
        data_c = resp.json()
    except httpx.TimeoutException:
        trace.append({"step": 3, "from": "B", "to": "C", "error": "TIMEOUT", "stopped_at": 3})
        return trace
    except Exception as e:
        trace.append({"step": 3, "from": "B", "to": "C", "error": str(e), "stopped_at": 3})
        return trace

    # Шаг 4: C → D (POST /confirmations)
    try:
        start = time.time()
        body_d = {"applicationId": data_c["applicationId"], "applicationStatus": data_c["applicationStatus"]}
        resp = httpx.post(f"{CONFIRMATIONS_URL}/confirmations", json=body_d, headers=headers, timeout=TIMEOUT)
        duration_ms = int((time.time() - start) * 1000)
        trace.append({"step": 4, "from": "C", "to": "D", "method": "POST", "url": "/confirmations",
                       "request": body_d, "status": resp.status_code, "body": resp.json() if resp.text else None, "durationMs": duration_ms})
        if resp.status_code != 201:
            trace.append({"error": f"Step 4 failed: HTTP {resp.status_code}", "stopped_at": 4})
            return trace
        data_d = resp.json()
        if data_d.get("applicationId") != data_c["applicationId"]:
            trace.append({"error": "applicationId mismatch between C and D"})
    except httpx.TimeoutException:
        trace.append({"step": 4, "from": "C", "to": "D", "error": "TIMEOUT", "stopped_at": 4})
        return trace
    except Exception as e:
        trace.append({"step": 4, "from": "C", "to": "D", "error": str(e), "stopped_at": 4})
        return trace

    trace.append({"completedAt": datetime.now(timezone.utc).isoformat()})
    return trace


def main():
    import sys
    case = "happy"
    for i, arg in enumerate(sys.argv):
        if arg == "--case" and i + 1 < len(sys.argv):
            case = sys.argv[i + 1]

    fixtures = {
        "happy": ("SYS-API", "learner-001"),
        "happy2": ("SYS-API", "learner-003"),
        "denied": ("SYS-API", "learner-002"),
    }

    if case not in fixtures:
        print(f"Unknown case: {case}. Available: {list(fixtures.keys())}", file=sys.stderr)
        sys.exit(1)

    course_code, learner_id = fixtures[case]
    trace = run_scenario(course_code, learner_id, case)

    os.makedirs("artifacts/runs", exist_ok=True)
    trace_id = trace[0]["traceId"]
    filename = f"artifacts/runs/{case}_{trace_id}.json"
    with open(filename, "w") as f:
        json.dump(trace, f, indent=2, ensure_ascii=False)

    print(json.dumps(trace, indent=2, ensure_ascii=False))

    last = trace[-1]
    if "error" in last or last.get("stopped_at"):
        print(f"\nE2E [{case}]: FAILED at step {last.get('stopped_at', 'unknown')}")
        sys.exit(1)
    print(f"\nE2E [{case}]: OK, trace saved to {filename}")


if __name__ == "__main__":
    main()
