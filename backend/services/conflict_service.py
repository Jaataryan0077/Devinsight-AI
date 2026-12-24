import os
import re

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from backend.services.ai_service import get_llm


load_dotenv()

DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"


# =========================
# Conflict Schema
# =========================

class RequirementConflict(BaseModel):

    requirement_1: str = Field(
        description="ID of the first conflicting requirement"
    )

    requirement_2: str = Field(
        description="ID of the second conflicting requirement"
    )

    conflict_type: str = Field(
        description=(
            "Type of genuine conflict: "
            "Direct Contradiction, "
            "Constraint Conflict, "
            "Scope Conflict, or "
            "Dependency Conflict"
        )
    )

    severity: str = Field(
        description="Severity: Low, Medium, or High"
    )

    explanation: str = Field(
        description="Why the requirements cannot both be satisfied"
    )

    evidence: str = Field(
        description="Exact requirement statements demonstrating the conflict"
    )

    recommendation: str = Field(
        description="Recommended way to resolve the conflict"
    )


class ConflictAnalysis(BaseModel):
    conflicts: list[RequirementConflict]


# =========================
# Structured LLM
# =========================

# =========================
# Conflict Detection
# =========================

def detect_conflicts(
    requirements: list[dict]
) -> list[dict]:

    # ---------------------------------
    # Development Mode
    # ---------------------------------

    if DEV_MODE:
        return _detect_explicit_conflicts(requirements)


    # ---------------------------------
    # Not enough requirements
    # ---------------------------------

    if len(requirements) < 2:
        return []


    # ---------------------------------
    # Prepare requirements
    # ---------------------------------

    requirements_text = "\n\n".join(
        f"{requirement['requirement_id']}: "
        f"{requirement['requirement']}"
        for requirement in requirements
    )


    # ---------------------------------
    # Gemini Prompt
    # ---------------------------------

    prompt = f"""
You are DevInsight AI, an expert software requirements engineer.

Your task is to identify ONLY genuine conflicts between
software requirements.

Requirements:

{requirements_text}


IMPORTANT DEFINITION:

A conflict exists ONLY when two requirements cannot reasonably
be satisfied at the same time.

Report a conflict only if there is strong textual evidence that
satisfying one requirement would violate another requirement.


VALID CONFLICT TYPES:

1. Direct Contradiction
   Two requirements explicitly demand opposite behavior.

2. Constraint Conflict
   Two requirements impose incompatible limits or constraints.

3. Scope Conflict
   One requirement includes/excludes functionality that another
   requirement explicitly requires/excludes.

4. Dependency Conflict
   One requirement creates a dependency that directly prevents
   another requirement from being satisfied.


DO NOT REPORT A CONFLICT when:

- Requirements merely discuss the same topic.
- Requirements could create an engineering challenge.
- Requirements could require additional resources.
- Requirements might reduce performance under some conditions.
- Requirements are related but can still both be satisfied.
- One requirement is vague or incomplete.
- You have to make assumptions that are not stated.
- There is only a possible trade-off rather than a contradiction.


IMPORTANT EXAMPLES:

Example 1:

REQ-001:
"The system should respond within 2 seconds."

REQ-002:
"The system should support 1000 concurrent users."

Result:
NO CONFLICT.

Both requirements can potentially be satisfied together.


Example 2:

REQ-001:
"The system must allow users to access their account
without authentication."

REQ-002:
"All account access must require authentication."

Result:
CONFLICT.

The requirements explicitly contradict each other.


Example 3:

REQ-001:
"Passwords must contain at least 12 characters."

REQ-002:
"Passwords must contain no more than 8 characters."

Result:
CONFLICT.

The constraints cannot both be satisfied.


Example 4:

REQ-001:
"The system must store user passwords."

REQ-002:
"The system must never store user passwords."

Result:
CONFLICT.

The requirements explicitly contradict each other.


STRICT RULE:

When uncertain, DO NOT report a conflict.

It is better to return an empty conflict list than to
incorrectly report a conflict.

Do not invent requirements or assumptions.

Return structured output only.
"""


    # ---------------------------------
    # Gemini Call
    # ---------------------------------

    try:
        response = get_llm().with_structured_output(ConflictAnalysis).invoke(prompt)
    except Exception:
        return _detect_explicit_conflicts(requirements)


    # ---------------------------------
    # Convert response
    # ---------------------------------

    return [
        conflict.model_dump()
        for conflict in response.conflicts
    ]


def _detect_explicit_conflicts(requirements: list[dict]) -> list[dict]:
    """Detect conflicts explicitly described in document text, without an LLM."""
    by_id = {item["requirement_id"]: item for item in requirements}
    contradiction_cues = ("however", "but", "inconsistent", "conflict", "even when", "despite")
    conflicts = []

    for item in requirements:
        statement = item["requirement"]
        lowered = statement.lower()
        if not any(cue in lowered for cue in contradiction_cues):
            continue

        references = re.findall(r"\b(?:FR|NFR|REQ)-\d+\b", statement, re.I)
        for referenced_id in references:
            referenced_id = referenced_id.upper()
            if referenced_id == item["requirement_id"] or referenced_id not in by_id:
                continue

            other = by_id[referenced_id]["requirement"]
            conflicts.append({
                "requirement_1": referenced_id,
                "requirement_2": item["requirement_id"],
                "conflict_type": "Direct Contradiction",
                "severity": "High",
                "explanation": "The document explicitly describes these statements as inconsistent and gives opposing behavior.",
                "evidence": f"{referenced_id}: {other}\n{item['requirement_id']}: {statement}",
                "recommendation": "Clarify the intended rule and update both statements so they express one consistent behavior.",
            })
            break

    return conflicts
