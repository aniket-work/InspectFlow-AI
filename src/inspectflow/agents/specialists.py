"""Specialist agents for inspection violation triage."""

from __future__ import annotations

import re

from inspectflow.knowledge.regulations import search_regulations
from inspectflow.models.schemas import (
    InspectionViolation,
    Severity,
    TriageResult,
    ViolationCategory,
)

CATEGORY_KEYWORDS: dict[ViolationCategory, list[str]] = {
    ViolationCategory.TEMPERATURE: ["temperature", "cold", "hot holding", "41f", "48f", "135f", "cooler", "freezer"],
    ViolationCategory.CROSS_CONTAMINATION: ["cross", "raw", "ready-to-eat", "cutting board", "separation", "sanitize"],
    ViolationCategory.PEST: ["rodent", "mouse", "droppings", "pest", "insect"],
    ViolationCategory.HYGIENE: ["hand", "glove", "bare", "hygiene", "wash"],
    ViolationCategory.EQUIPMENT: ["dishwasher", "sanitizer", "ppm", "warewash", "equipment"],
    ViolationCategory.DOCUMENTATION: ["log", "record", "documentation", "incomplete", "haccp"],
    ViolationCategory.ALLERGEN: ["allergen", "nut", "pesto", "matrix", "declaration"],
    ViolationCategory.WATER: ["drain", "plumbing", "water", "standing", "sewage"],
}


def classify_agent(violation: InspectionViolation, trace: list[str]) -> ViolationCategory:
    text = f"{violation.description} {violation.inspector_notes}".lower()
    best_category = ViolationCategory.HYGIENE
    best_score = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > best_score:
            best_score = score
            best_category = category

    trace.append(f"ClassifierAgent: mapped to {best_category.value} (score={best_score})")
    return best_category


def severity_agent(category: ViolationCategory, violation: InspectionViolation, trace: list[str]) -> Severity:
    text = f"{violation.description} {violation.inspector_notes}".lower()

    if category == ViolationCategory.PEST and any(k in text for k in ("droppings", "rodent", "mouse")):
        trace.append("SeverityAgent: pest evidence -> CRITICAL")
        return Severity.CRITICAL

    if category == ViolationCategory.TEMPERATURE:
        temps = [int(m.group(1)) for m in re.finditer(r"(\d{2,3})f", text)]
        if temps and max(temps) >= 45:
            trace.append("SeverityAgent: cold hold above 45F -> CRITICAL")
            return Severity.CRITICAL
        trace.append("SeverityAgent: temperature deviation -> MAJOR")
        return Severity.MAJOR

    if category == ViolationCategory.CROSS_CONTAMINATION:
        trace.append("SeverityAgent: cross-contamination during service -> CRITICAL")
        return Severity.CRITICAL

    if category == ViolationCategory.ALLERGEN:
        trace.append("SeverityAgent: missing allergen disclosure -> MAJOR")
        return Severity.MAJOR

    if category == ViolationCategory.EQUIPMENT and "ppm" in text:
        trace.append("SeverityAgent: failed sanitizer concentration -> MAJOR")
        return Severity.MAJOR

    if category == ViolationCategory.DOCUMENTATION:
        trace.append("SeverityAgent: incomplete logs -> MINOR")
        return Severity.MINOR

    if category == ViolationCategory.WATER:
        trace.append("SeverityAgent: drainage maintenance -> ADVISORY")
        return Severity.ADVISORY

    trace.append("SeverityAgent: default hygiene issue -> MAJOR")
    return Severity.MAJOR


def regulation_agent(category: ViolationCategory, violation: InspectionViolation, trace: list[str]) -> list[str]:
    hits = search_regulations(violation.description, category=category.value, top_k=2)
    refs = [f"{h.code}: {h.title}" for h in hits]
    trace.append(f"RegulationAgent: retrieved {len(refs)} code references")
    return refs


def action_planner_agent(
    category: ViolationCategory,
    severity: Severity,
    violation: InspectionViolation,
    trace: list[str],
) -> tuple[list[str], int]:
    actions: list[str] = []
    follow_up = 30

    if category == ViolationCategory.TEMPERATURE:
        actions = [
            "Discard or rapidly cool affected product",
            "Repair or redistribute cooler load; verify with calibrated probe",
            "Re-inspect within 24 hours",
        ]
        follow_up = 1 if severity == Severity.CRITICAL else 7

    elif category == ViolationCategory.CROSS_CONTAMINATION:
        actions = [
            "Stop service on affected prep line",
            "Sanitize all contact surfaces; retrain on color-coded boards",
            "Document corrective action in shift log",
        ]
        follow_up = 3

    elif category == ViolationCategory.PEST:
        actions = [
            "Engage licensed pest control within 24 hours",
            "Remove contaminated product; deep clean dry storage",
            "Seal entry points behind shelving",
        ]
        follow_up = 1

    elif category == ViolationCategory.ALLERGEN:
        actions = [
            "Update allergen matrix and menu signage same day",
            "Brief front-of-house on pesto tree-nut content",
            "Retain revision history for next inspection",
        ]
        follow_up = 14

    elif category == ViolationCategory.EQUIPMENT:
        actions = [
            "Service chemical dispenser; verify ppm with test strips",
            "Re-wash affected ware before reuse",
            "Add daily sanitizer check to opening checklist",
        ]
        follow_up = 7

    elif category == ViolationCategory.DOCUMENTATION:
        actions = [
            "Complete missing temperature logs with supervisor sign-off",
            "Enable digital probe auto-logging if available",
        ]
        follow_up = 14

    elif category == ViolationCategory.WATER:
        actions = [
            "Submit maintenance ticket for drain cleaning",
            "Monitor for pest attractants after flow restored",
        ]
        follow_up = 30

    else:
        actions = [
            "Enforce glove change policy at expo",
            "Post handwashing reminder at hand sink",
        ]
        follow_up = 7

    trace.append(f"ActionPlannerAgent: {len(actions)} steps, follow-up {follow_up}d")
    return actions, follow_up


def triage_violation(violation: InspectionViolation) -> TriageResult:
    trace: list[str] = []
    trace.append("CoordinatorAgent: received violation for triage")

    category = classify_agent(violation, trace)
    severity = severity_agent(category, violation, trace)
    refs = regulation_agent(category, violation, trace)
    actions, follow_up = action_planner_agent(category, severity, violation, trace)

    confidence = 0.72
    if refs:
        confidence += 0.08
    if severity in (Severity.CRITICAL, Severity.MAJOR):
        confidence += 0.05
    confidence = min(confidence, 0.95)

    trace.append("CoordinatorAgent: triage complete")
    return TriageResult(
        violation_id=violation.violation_id,
        category=category,
        severity=severity,
        regulation_refs=refs,
        recommended_actions=actions,
        follow_up_days=follow_up,
        confidence=round(confidence, 2),
        agent_trace=trace,
    )
