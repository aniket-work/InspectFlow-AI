"""Food code regulation knowledge base for RAG retrieval."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RegulationChunk:
    code: str
    title: str
    body: str
    category: str


REGULATIONS: list[RegulationChunk] = [
    RegulationChunk(
        code="FDA-3-401",
        title="Cold Holding Temperature",
        body="Potentially hazardous foods must be maintained at 41F (5C) or below during cold holding.",
        category="temperature_control",
    ),
    RegulationChunk(
        code="FDA-3-403",
        title="Hot Holding Temperature",
        body="Potentially hazardous foods must be maintained at 135F (57C) or above during hot holding.",
        category="temperature_control",
    ),
    RegulationChunk(
        code="FDA-3-302",
        title="Food Separation",
        body="Raw animal foods must be separated from ready-to-eat foods during storage and preparation.",
        category="cross_contamination",
    ),
    RegulationChunk(
        code="FDA-4-601",
        title="Equipment Food-Contact Surfaces",
        body="Food-contact surfaces must be cleaned and sanitized between uses with different raw foods.",
        category="equipment_sanitation",
    ),
    RegulationChunk(
        code="FDA-4-703",
        title="Manual Warewashing Sanitization",
        body="Sanitizing solutions must meet manufacturer concentration; test strips required.",
        category="equipment_sanitation",
    ),
    RegulationChunk(
        code="FDA-2-301",
        title="Handwashing and Bare Hand Contact",
        body="Employees must wash hands before food prep; bare hand contact with RTE food requires approved procedures.",
        category="employee_hygiene",
    ),
    RegulationChunk(
        code="FDA-8-304",
        title="Allergen Disclosure",
        body="Establishments must maintain accurate allergen information for menu items containing major allergens.",
        category="allergen_handling",
    ),
    RegulationChunk(
        code="FDA-6-501",
        title="Pest Prevention",
        body="Premises must be maintained to prevent pests; evidence of pests requires immediate corrective action.",
        category="pest_control",
    ),
    RegulationChunk(
        code="FDA-5-501",
        title="Plumbing and Drainage",
        body="Plumbing must be maintained in good repair; drains must function to prevent standing water.",
        category="water_quality",
    ),
    RegulationChunk(
        code="FDA-8-501",
        title="Record Keeping",
        body="Temperature logs and HACCP records must be maintained and available for inspection.",
        category="documentation",
    ),
]


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def search_regulations(query: str, category: str | None = None, top_k: int = 3) -> list[RegulationChunk]:
    """Lightweight lexical RAG stand-in for the PoC."""
    query_tokens = _tokenize(query)
    scored: list[tuple[float, RegulationChunk]] = []

    for chunk in REGULATIONS:
        if category and chunk.category != category:
            continue
        body_tokens = _tokenize(chunk.body + " " + chunk.title)
        overlap = len(query_tokens & body_tokens)
        category_boost = 2.0 if category and chunk.category == category else 0.0
        score = overlap + category_boost
        if score > 0:
            scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]] or REGULATIONS[:top_k]
