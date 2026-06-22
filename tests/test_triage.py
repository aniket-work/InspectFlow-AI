from __future__ import annotations

import json
from pathlib import Path

import pytest

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inspectflow.agents.graph import run_batch_triage
from inspectflow.models.schemas import InspectionViolation, Severity


@pytest.fixture
def sample_violations() -> list[InspectionViolation]:
    data = json.loads((ROOT / "data" / "sample_violations.json").read_text())
    return [InspectionViolation(**item) for item in data]


def test_batch_triage_processes_all(sample_violations: list[InspectionViolation]) -> None:
    report = run_batch_triage(sample_violations)
    assert report.processed == len(sample_violations)
    assert len(report.results) == len(sample_violations)


def test_critical_violations_detected(sample_violations: list[InspectionViolation]) -> None:
    report = run_batch_triage(sample_violations)
    assert report.critical_count >= 2


def test_each_result_has_actions(sample_violations: list[InspectionViolation]) -> None:
    report = run_batch_triage(sample_violations)
    for r in report.results:
        assert r.recommended_actions
        assert r.regulation_refs
        assert r.follow_up_days > 0


def test_pest_violation_is_critical() -> None:
    v = InspectionViolation(
        violation_id="T-1",
        establishment="Test Kitchen",
        description="Mouse droppings behind dry storage",
        observed_at="2026-04-12",
    )
    report = run_batch_triage([v])
    assert report.results[0].severity == Severity.CRITICAL
