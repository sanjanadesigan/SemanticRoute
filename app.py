import os
import requests

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from gateway import process_query
from database import (
    initialize_database,
    get_logs,
    reserve_request
)
from metrics import summarize_requests

app = FastAPI(title="SemanticRoute")

class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    threshold: float = Field(default=0.85, ge=0.85, le=1)

@app.get("/", response_class=HTMLResponse)
def home():
    path = Path(__file__).parent / "index.html"
    return path.read_text(encoding="utf-8")

@app.post("/query")
def query_endpoint(request: QueryRequest):

    if not request.query.strip():
        raise HTTPException(400, "Question cannot be empty")

    try:
        initialize_database()

        limit = int(os.getenv("DAILY_REQUEST_LIMIT", "10"))

        if not reserve_request(limit):
            raise HTTPException(
                429,
                "Daily demo limit reached. Try again tomorrow."
            )

        return process_query(
            request.query,
            request.threshold
        )

    except HTTPException:
        raise

    except requests.RequestException:
        raise HTTPException(
            503,
            "AI provider unavailable or quota exceeded."
        )

    except Exception:
        raise HTTPException(
            500,
            "Request processing failed."
        )

@app.get("/metrics")
def metrics_endpoint():
    initialize_database()
    return summarize_requests(get_logs())

@app.get("/logs")
def logs_endpoint():
    initialize_database()

    logs = get_logs()[:50]

    return [
        {
            key: value
            for key, value in row.items()
            if key != "query"
        }
        for row in logs
    ]