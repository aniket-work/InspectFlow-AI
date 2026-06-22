from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    ADVISORY = "advisory"


class ViolationCategory(str, Enum):
    TEMPERATURE = "temperature_control"
    CROSS_CONTAMINATION = "cross_contamination"
    PEST = "pest_control"
    HYGIENE = "employee_hygiene"
    EQUIPMENT = "equipment_sanitation"
    DOCUMENTATION = "documentation"
    ALLERGEN = "allergen_handling"
    WATER = "water_quality"


class InspectionViolation(BaseModel):
    violation_id: str
    establishment: str
    description: str
    observed_at: str
  # ISO date string
    inspector_notes: str = ""


class TriageResult(BaseModel):
    violation_id: str
    category: ViolationCategory
    severity: Severity
    regulation_refs: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    follow_up_days: int
    confidence: float = Field(ge=0.0, le=1.0)
    agent_trace: list[str] = Field(default_factory=list)


class BatchTriageReport(BaseModel):
    establishment: str
    processed: int
    critical_count: int
    major_count: int
    minor_count: int
    advisory_count: int
    results: list[TriageResult]
    summary_stats: dict[str, Any] = Field(default_factory=dict)
