"""LangGraph-style orchestration for multi-agent triage."""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from inspectflow.agents.specialists import triage_violation
from inspectflow.models.schemas import (
    BatchTriageReport,
    InspectionViolation,
    Severity,
    TriageResult,
)


class TriageState(TypedDict):
    violations: list[InspectionViolation]
    results: list[TriageResult]
    establishment: str
    index: int


def _load_batch(state: TriageState) -> TriageState:
    return state


def _process_next(state: TriageState) -> TriageState:
    idx = state["index"]
    violations = state["violations"]
    if idx >= len(violations):
        return state

    result = triage_violation(violations[idx])
    state["results"].append(result)
    state["index"] = idx + 1
    return state


def _should_continue(state: TriageState) -> str:
    if state["index"] < len(state["violations"]):
        return "process"
    return "summarize"


def _summarize(state: TriageState) -> TriageState:
    return state


def build_triage_graph() -> Any:
    graph = StateGraph(TriageState)
    graph.add_node("load", _load_batch)
    graph.add_node("process", _process_next)
    graph.add_node("summarize", _summarize)

    graph.set_entry_point("load")
    graph.add_edge("load", "process")
    graph.add_conditional_edges("process", _should_continue, {"process": "process", "summarize": "summarize"})
    graph.add_edge("summarize", END)
    return graph.compile()


def run_batch_triage(violations: list[InspectionViolation]) -> BatchTriageReport:
    if not violations:
        raise ValueError("No violations supplied")

    establishment = violations[0].establishment
    graph = build_triage_graph()
    final = graph.invoke(
        {
            "violations": violations,
            "results": [],
            "establishment": establishment,
            "index": 0,
        }
    )

    results: list[TriageResult] = final["results"]
    counts = {s: 0 for s in Severity}
    category_counts: dict[str, int] = {}

    for r in results:
        counts[r.severity] += 1
        category_counts[r.category.value] = category_counts.get(r.category.value, 0) + 1

    return BatchTriageReport(
        establishment=establishment,
        processed=len(results),
        critical_count=counts[Severity.CRITICAL],
        major_count=counts[Severity.MAJOR],
        minor_count=counts[Severity.MINOR],
        advisory_count=counts[Severity.ADVISORY],
        results=results,
        summary_stats={
            "avg_confidence": round(sum(r.confidence for r in results) / len(results), 2),
            "avg_follow_up_days": round(sum(r.follow_up_days for r in results) / len(results), 1),
            "category_distribution": category_counts,
        },
    )
