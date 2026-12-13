"""
Service D — Confirmation (готовая реализация)
POST /confirmations
"""
import time
import uuid
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
from starlette.requests import Request

app = FastAPI(title="Confirmations Service", version="1.0.0")


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "confirmations"}


@app.get("/openapi.json")
def get_openapi():
    return app.openapi()


@app.post("/confirmations", status_code=201)
async def create_confirmation(
    request: Request,
    x_trace_id: str = Header(None),
):
    start = time.time()

    if x_trace_id is None:
        duration_ms = int((time.time() - start) * 1000)
        return JSONResponse(
            status_code=422,
            content={"code": "MISSING_TRACE_ID", "durationMs": duration_ms},
        )

    try:
        body = await request.json()
        application_id = body["applicationId"]
        application_status = body["applicationStatus"]
    except Exception:
        duration_ms = int((time.time() - start) * 1000)
        return JSONResponse(
            status_code=422,
            content={"code": "INVALID_REQUEST", "message": "applicationId and applicationStatus required", "durationMs": duration_ms},
        )

    if not application_id or application_status != "REGISTERED":
        duration_ms = int((time.time() - start) * 1000)
        return JSONResponse(
            status_code=422,
            content={"code": "INVALID_APPLICATION", "message": "Non-empty applicationId and REGISTERED status required", "durationMs": duration_ms},
        )

    duration_ms = int((time.time() - start) * 1000)
    return {
        "confirmationId": f"conf-{str(uuid.uuid4())[:6]}",
        "applicationId": application_id,
        "status": "CONFIRMED",
        "traceId": x_trace_id,
        "durationMs": duration_ms,
    }
