import requests

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from gateway import process_query
from database import initialize_database, get_logs
from metrics import summarize_requests

app = FastAPI(title="SemanticRoute")

initialize_database()

class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    threshold: float = Field(default=0.85, ge=0, le=1)

@app.get("/")
def home():
    return {
        "application": "SemanticRoute",
        "status": "running"
    }

@app.post("/query")
def query_endpoint(request: QueryRequest):
    try:
        return process_query(
            request.query,
            threshold=request.threshold
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except requests.RequestException as error:
        raise HTTPException(
            status_code=503,
            detail=f"Ollama request failed: {error}"
        )

@app.get("/logs")
def logs_endpoint():
    return get_logs()

@app.get("/metrics")
def metrics_endpoint():
    logs = get_logs()
    return summarize_requests(logs)