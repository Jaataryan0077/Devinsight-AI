import os
import re

from pydantic import BaseModel, Field

from backend.services.ai_service import get_llm


# =========================
# Development Mode
# =========================

DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"


# =========================
# Requirement Schema
# =========================

class Requirement(BaseModel):
    requirement_id: str = Field(
        description="Unique requirement identifier such as REQ-001"
    )

    requirement: str = Field(
        description="The complete requirement statement"
    )

    category: str = Field(
        description="Requirement category such as Functional, Non-Functional, Security, Performance, or Usability"
    )


class RequirementList(BaseModel):
    requirements: list[Requirement]


# =========================
# Structured LLM
# =========================

# =========================
# Mock Requirement Extraction
# =========================

def mock_extract_requirements(context: str) -> list[dict]:
    """
    Extract the indexed requirements without calling Gemini.

    In development mode, retrieved chunks are tagged with their original
    requirement IDs by the pipeline. Keep a fallback for older untagged
    Chroma records.
    """
    requirements = []
    tagged_pattern = re.compile(r"^\[([A-Z]+-\d+)\]\s*(.+)$")

    for line in context.splitlines():
        line = line.strip()
        if not line:
            continue

        match = tagged_pattern.match(line)
        if match:
            requirement_id, requirement_text = match.groups()
        else:
            requirement_id = f"REQ-{len(requirements) + 1:03d}"
            requirement_text = line

        requirements.append({
            "requirement_id": requirement_id,
            "requirement": requirement_text.strip(),
            "category": _classify_requirement(requirement_id, requirement_text),
        })

    return requirements


def _classify_requirement(requirement_id: str, requirement_text: str) -> str:
    if requirement_id.startswith("AMB-"):
        return "Ambiguity"
    if requirement_id.startswith("CON-"):
        return "Conflict"

    text = requirement_text.lower()
    if any(term in text for term in (
        "respond", "response time", "quickly", "fast", "load", "concurrent",
        "available", "latency", "within "
    )):
        return "Performance"
    if any(term in text for term in (
        "password", "payment", "secure", "authentication", "authorization",
        "protect", "plain text"
    )):
        return "Security"
    if any(term in text for term in ("easy to use", "user friendly", "user-friendly", "interface", "usability", "everyone")):
        return "Usability"
    if requirement_id.startswith("NFR-"):
        return "Non-Functional"
    return "Functional"


# =========================
# Requirement Extraction
# =========================

def extract_requirements(context: str) -> list[dict]:

    # Development mode:
    # Do not consume Gemini API quota.
    if DEV_MODE:
        return mock_extract_requirements(context)

    # Real Gemini mode
    prompt = f"""
You are DevInsight AI, an expert software requirements engineer.

Extract the software requirements from the provided document context.

Rules:

1. Extract only requirements explicitly present in the context.
2. Do not invent or add requirements.
3. Preserve the original meaning and wording as closely as possible.
4. Give every requirement a unique ID:
   REQ-001, REQ-002, REQ-003, etc.
5. Classify each requirement as one of:
   - Functional
   - Non-Functional
   - Security
   - Performance
   - Usability
   - Other

Document Context:
{context}
"""

    try:
        response = get_llm().with_structured_output(RequirementList).invoke(prompt)
    except Exception:
        return mock_extract_requirements(context)

    return [
        requirement.model_dump()
        for requirement in response.requirements
    ]
