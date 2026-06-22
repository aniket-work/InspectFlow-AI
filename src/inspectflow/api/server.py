"""FastAPI surface for InspectFlow-AI."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from inspectflow.agents.graph import run_batch_triage
from inspectflow.models.schemas import BatchTriageReport, InspectionViolation, TriageResult

DATA_PATH = Path(__file__).resolve().parents[3] / "data" / "sample_violations.json"
FRONTEND = Path(__file__).resolve().parents[3] / "frontend" / "index.html"

app = FastAPI(
    title="InspectFlow-AI",
    description="Multi-agent food safety inspection triage API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "inspectflow-ai"}


@app.get("/")
def dashboard() -> FileResponse:
    if not FRONTEND.exists():
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return FileResponse(FRONTEND)


@app.get("/api/violations/sample", response_model=list[InspectionViolation])
def sample_violations() -> list[InspectionViolation]:
    if not DATA_PATH.exists():
        raise HTTPException(status_code=404, detail="Sample data missing")
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return [InspectionViolation(**item) for item in raw]


@app.post("/api/triage", response_model=BatchTriageReport)
def triage_batch(violations: list[InspectionViolation]) -> BatchTriageReport:
    if not violations:
        raise HTTPException(status_code=400, detail="Empty violation list")
    return run_batch_triage(violations)


@app.post("/api/triage/sample", response_model=BatchTriageReport)
def triage_sample() -> BatchTriageReport:
    violations = sample_violations()
    return run_batch_triage(violations)


@app.post("/api/triage/one", response_model=TriageResult)
def triage_one(violation: InspectionViolation) -> TriageResult:
    return run_batch_triage([violation]).results[0]
