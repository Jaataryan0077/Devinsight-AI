from pydantic import BaseModel


# =========================
# Analysis Request
# =========================

class AnalysisRequest(BaseModel):
    question: str
    document_id: str


# =========================
# Requirement Analysis
# =========================

class RequirementIssueResponse(BaseModel):
    issue: str
    severity: str
    evidence: str
    explanation: str
    recommendation: str


# =========================
# Quality Score
# =========================

class QualityScore(BaseModel):
    overall_score: int
    ambiguity_score: int
    completeness_score: int
    testability_score: int
    security_score: int
    clarity_score: int


# =========================
# Requirement
# =========================

class RequirementResponse(BaseModel):
    requirement_id: str
    requirement: str
    category: str


# =========================
# Requirement Conflict
# =========================

class ConflictResponse(BaseModel):
    requirement_1: str
    requirement_2: str
    conflict_type: str
    severity: str
    explanation: str
    evidence: str
    recommendation: str


# =========================
# Test Case
# =========================

class TestCaseResponse(BaseModel):
    requirement_id: str
    test_case_id: str
    test_description: str
    preconditions: str
    test_steps: list[str]
    expected_result: str
    priority: str


# =========================
# Complete Analysis Response
# =========================

class AnalysisResponse(BaseModel):
    question: str

    analysis: list[RequirementIssueResponse]

    quality_score: QualityScore

    requirements: list[RequirementResponse]

    conflicts: list[ConflictResponse]

    test_cases: list[TestCaseResponse]

    sources: list[str]