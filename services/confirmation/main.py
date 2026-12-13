"""
Service D — Confirmation
Каркас: реализуйте метод POST /confirmations по карточке.
"""
from fastapi import FastAPI

app = FastAPI(title="Confirmation Service", version="0.1.0")


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "confirmation"}


@app.get("/openapi.json")
def get_openapi():
    return app.openapi()


@app.post("/confirmations")
def create_confirmation():
    """
    TODO: реализуйте по карточке команды D.
    """
    pass
