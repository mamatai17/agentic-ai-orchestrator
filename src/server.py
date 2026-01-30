from fastapi import FastAPI
from pydantic import BaseModel
from src.workflow import run_workflow

app = FastAPI(title="Agentic Orchestrator", version="1.0.0")

class RunRequest(BaseModel):
    query: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/run")
def run(req: RunRequest):
    return run_workflow(req.query)
