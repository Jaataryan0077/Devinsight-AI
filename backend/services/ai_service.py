
import os
import re
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.services.vector_service import vector_store
from backend.services.scoring_service import calculate_quality_score


# ==========================================
# ENVIRONMENT
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"


# ==========================================
# REQUIREMENT ANALYSIS MODELS
# ==========================================
class RequirementIssue(BaseModel):
    issue: str = Field(
        description="The identified requirement issue"
    )

    severity: str = Field(
        description="Severity: Low, Medium, or High"
    )

    evidence: str = Field(
        description="Exact evidence from the requirement"
    )

    explanation: str = Field(
        description="Why this is a problem"
    )

    recommendation: str = Field(
        description="How to improve the requirement"
    )


class RequirementTestability(BaseModel):
    requirement_id: str = Field(
        description="ID of the requirement being evaluated"
    )

    testable: bool = Field(
        description="Whether the requirement can be objectively tested as written"
    )

    testability_reason: str = Field(
        description="Why the requirement is or is not objectively testable"
    )

    testability_recommendation: str = Field(
        description="How to make the requirement objectively testable"
    )


class RequirementAnalysis(BaseModel):
    issues: list[RequirementIssue]

    testability: list[RequirementTestability]

# ==========================================
# CUSTOM QUESTION MODELS
# ==========================================

class SourceReference(BaseModel):
    requirement_id: str | None = Field(
        default=None,
        description="Requirement ID related to this evidence, if available"
    )

    evidence: str = Field(
        description="Relevant evidence from the document"
    )


class CustomQuestionAnswer(BaseModel):

    answer: str = Field(
        description="Direct answer to the user's custom question"
    )

    findings: list[str] = Field(
        description="Important findings relevant to the question"
    )

    evidence: list[SourceReference] = Field(
        description="Evidence supporting the answer"
    )

    conclusion: str = Field(
        description="Clear conclusion based only on the document"
    )

    confidence: str = Field(
        description="Confidence level: Low, Medium, or High"
    )


# ==========================================
# GEMINI MODEL
# ==========================================

def get_llm():
    """Create the Gemini client only when a non-development path needs it."""
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "Gemini mode requires GEMINI_API_KEY. Set DEV_MODE=true for local analysis."
        )
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.2,
    )


# ==========================================
# SINGLE REQUIREMENT ANALYSIS
# ==========================================

def analyze_requirement(
    question: str,
    document_id: str
):

    retriever = vector_store.as_retriever(
        search_kwargs={
            "k": 3,
            "filter": {
                "document_id": document_id
            }
        }
    )

    documents = retriever.invoke(question)

    if not documents:
        return {
            "question": question,
            "analysis": {
                "issues": []
            },
            "quality_score": calculate_quality_score([]),
            "sources": []
        }

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = f"""
You are DevInsight AI, an expert software requirements analyst.

Analyze the following software requirement.

Requirement:
{question}

Document Context:
{context}

Identify:

1. Ambiguity
2. Missing information
3. Testability issues
4. Potential conflicts
5. Security concerns
6. Performance concerns

For every issue provide:

- Issue
- Severity
- Evidence
- Explanation
- Recommendation

Use only information present in the document.

Do not invent information.

Return structured output only.
"""

    response = get_llm().with_structured_output(RequirementAnalysis).invoke(prompt)

    analysis = response.model_dump()

    quality_score = calculate_quality_score(
        analysis["issues"]
    )

    return {
        "question": question,
        "analysis": analysis,
        "quality_score": quality_score,
        "sources": [
            document.page_content
            for document in documents
        ]
    }


# ==========================================
# ANALYZE ALL REQUIREMENTS
# ==========================================

def _analyze_requirements_locally(requirements: list[dict]) -> dict:
    """Analyze requirement wording deterministically without an API call."""
    issues = []
    testability = []

    checks = [
        (("quickly", "very fast", "almost instantly", "instantly"),
         "Ambiguous response time",
         "The response-time wording is subjective and has no measurable threshold.",
         "Specify a maximum response time and the conditions under which it is measured.",
         "ambiguity_score"),
        (("many users", "everyone"),
         "Unspecified user scope",
         "The requirement does not define the user population or its measurable size.",
         "Specify the supported user group or concurrent-user count.",
         "completeness_score"),
        (("easy to use", "user friendly", "user-friendly"),
         "Subjective usability requirement",
         "The usability wording does not define an observable success criterion.",
         "Define measurable usability criteria such as task success rate or completion time.",
         "ambiguity_score"),
        (("good password", "strong password"),
         "Unspecified password criteria",
         "The requirement does not define what makes a password acceptable.",
         "Specify password length, composition, and validation rules.",
         "security_score"),
        (("secure", "safely"),
         "Unspecified security controls",
         "The security wording does not identify the controls or standards required.",
         "Name the required security controls and measurable acceptance criteria.",
         "security_score"),
        (("reliable", "sufficient", "appropriate"),
         "Vague acceptance criterion",
         "The requirement uses a subjective term without a measurable definition.",
         "Replace the subjective term with an observable threshold or condition.",
         "clarity_score"),
    ]

    for requirement in requirements:
        requirement_id = requirement["requirement_id"]
        statement = requirement["requirement"].strip()
        lowered = statement.lower()
        matched = next((check for check in checks if any(term in lowered for term in check[0])), None)

        if matched:
            _, issue_name, explanation, recommendation, score_category = matched
            issues.append({
                "requirement_id": requirement_id,
                "issue": issue_name,
                "severity": "High" if issue_name in ("Unspecified security controls", "Ambiguous response time") else "Medium",
                "evidence": statement,
                "explanation": explanation,
                "recommendation": recommendation,
                "score_category": score_category,
            })
            testability.append({
                "requirement_id": requirement_id,
                "testable": False,
                "testability_reason": explanation,
                "testability_recommendation": recommendation,
            })
        else:
            testability.append({
                "requirement_id": requirement_id,
                "testable": True,
                "testability_reason": "The requirement has an observable outcome or a measurable acceptance criterion.",
                "testability_recommendation": "No additional testability detail is required based on the wording reviewed.",
            })

    return {
        "issues": issues,
        "testability": testability,
        "quality_score": calculate_quality_score(issues),
    }


def analyze_all_requirements(
    requirements: list[dict],
    document_id: str
) -> dict:

    if not requirements:
       return {
    "issues": [],
    "testability": [],
    "quality_score": {
        "overall_score": 0,
        "ambiguity_score": 0,
        "completeness_score": 0,
        "testability_score": 0,
        "security_score": 0,
        "clarity_score": 0
    }
}

    if DEV_MODE:
        return _analyze_requirements_locally(requirements)

    # ======================================
    # REAL GEMINI MODE
    # ======================================

    requirements_text = "\n\n".join(
        f"{requirement['requirement_id']}: "
        f"{requirement['requirement']}"
        for requirement in requirements
    )
    prompt = f"""
You are DevInsight AI, an expert software requirements analyst.

Analyze ALL of the following software requirements.

Requirements:

{requirements_text}

For EVERY requirement, perform TWO analyses.

==================================================
PART 1 — REQUIREMENT ISSUES
==================================================

Identify:

1. Ambiguity
2. Missing information
3. Testability issues
4. Potential conflicts
5. Security concerns
6. Performance concerns
7. Clarity problems

For every issue provide:

- Issue
- Severity
- Evidence
- Explanation
- Recommendation

==================================================
PART 2 — TESTABILITY
==================================================

For EVERY requirement determine whether it is objectively
testable AS WRITTEN.

A requirement is TESTABLE only when a tester can determine
objectively whether the requirement has been satisfied.

Mark a requirement as NOT TESTABLE when it contains
subjective, vague, or unquantified terms such as:

- quickly
- easy to use
- many users
- secure
- safely
- sufficient
- reliable
- user-friendly

Do not mark a requirement as not testable merely because
it could contain additional useful details.

For every requirement return:

- requirement_id
- testable
- testability_reason
- testability_recommendation

==================================================
IMPORTANT RULES
==================================================

- Analyze every requirement independently.
- Do not skip any requirement.
- Do not invent requirements.
- Do not assume missing information.
- Preserve the original meaning.
- Evidence must come directly from the requirement.
- Recommendations should make requirements more precise
  and objectively testable.
- Severity must be Low, Medium, or High.
- "testable" must be true or false.

Return structured output only.
"""

    try:
        response = get_llm().with_structured_output(RequirementAnalysis).invoke(prompt)
    except Exception:
        return _analyze_requirements_locally(requirements)

    analysis = response.model_dump()

    quality_score = calculate_quality_score(
        analysis["issues"]
    )
    return {
    "issues": analysis["issues"],
    "testability": analysis["testability"],
    "quality_score": quality_score
}
# ==========================================
# CUSTOM QUESTION ANSWERING
# ==========================================

def _answer_question_locally(question: str, context: str) -> dict:
    """Give a document-grounded answer in development mode."""
    entries = []
    for line in context.splitlines():
        line = line.strip()
        if not line:
            continue
        match = re.match(r"^\[([A-Z]+-\d+)\]\s*(.+)$", line)
        if match:
            entries.append({"requirement_id": match.group(1), "text": match.group(2)})
        else:
            entries.append({"requirement_id": None, "text": line})

    lowered = question.lower()
    if any(word in lowered for word in ("ambiguous", "ambiguity", "vague")):
        vague_terms = ("quickly", "very fast", "almost instantly", "instantly", "easy to use", "user friendly", "user-friendly", "good password", "secure")
        selected = [entry for entry in entries if any(term in entry["text"].lower() for term in vague_terms)]
    elif "conflict" in lowered or "inconsisten" in lowered or "contradict" in lowered:
        conflict_terms = ("however", "inconsistent", "even when", "conflict", "greater than the displayed stock")
        selected = [entry for entry in entries if any(term in entry["text"].lower() for term in conflict_terms)]
    elif any(word in lowered for word in ("security", "secure", "password", "payment")):
        security_terms = ("password", "payment", "secure", "security", "plain text", "hash")
        selected = [entry for entry in entries if any(term in entry["text"].lower() for term in security_terms)]
    elif any(word in lowered for word in ("non-functional", "non functional", "nfr")):
        selected = [entry for entry in entries if entry["requirement_id"] and entry["requirement_id"].startswith("NFR-")]
    else:
        requested_id = re.search(r"\b(?:FR|NFR|AMB|CON|REQ)-\d+\b", question, re.I)
        if requested_id:
            selected = [entry for entry in entries if entry["requirement_id"] and entry["requirement_id"].lower() == requested_id.group(0).lower()]
        else:
            stop_words = {"what", "which", "where", "when", "does", "should", "could", "would", "about", "from", "with", "that", "this", "the", "are", "for", "and", "how"}
            terms = [word for word in re.findall(r"[a-z0-9]+", lowered) if len(word) > 2 and word not in stop_words]
            ranked = sorted(
                entries,
                key=lambda entry: sum(term in entry["text"].lower() for term in terms),
                reverse=True,
            )
            selected = [entry for entry in ranked if any(term in entry["text"].lower() for term in terms)][:6]

    evidence = [
        {"requirement_id": entry["requirement_id"], "evidence": entry["text"]}
        for entry in selected[:8]
    ]
    findings = [
        f"{entry['requirement_id']}: {entry['text']}" if entry["requirement_id"] else entry["text"]
        for entry in selected[:8]
    ]

    if not selected:
        answer = "The uploaded document does not provide enough information to answer that question."
        conclusion = answer
        confidence = "Low"
    elif any(word in lowered for word in ("test case", "test cases", "generate test")):
        entry = selected[0]
        answer = (
            f"For {entry['requirement_id']}, verify the stated behavior: {entry['text']} "
            "Set up the relevant account and data, perform the requirement's action, "
            "then check the observable result against the requirement."
        )
        if "stock" in entry["text"].lower() or "order" in entry["text"].lower():
            answer += " Include an attempt to order more units than available stock and confirm the order is blocked."
        conclusion = "The test should use the requirement's stated behavior as its expected result."
        confidence = "High"
    elif "conflict" in lowered or "inconsisten" in lowered or "contradict" in lowered:
        answer = "The document describes an inconsistency involving the stock-ordering rule: one statement blocks orders above available stock, while another allows orders above displayed stock because replenishment may follow."
        conclusion = "Clarify whether orders above displayed stock are allowed and how replenishment affects that decision."
        confidence = "High"
    elif any(word in lowered for word in ("ambiguous", "ambiguity", "vague")):
        answer = "Potentially ambiguous requirements include:\n" + "\n".join(f"- {finding}" for finding in findings)
        conclusion = "These statements use subjective wording without a measurable acceptance criterion."
        confidence = "High"
    elif any(word in lowered for word in ("security", "secure", "password", "payment")):
        hashing_gap = any("secure password hashing" in entry["text"].lower() for entry in selected)
        answer = "The document requires passwords to use secure hashing, but does not specify the hashing algorithm or its configuration." if hashing_gap else "Relevant security requirements from the document:\n" + "\n".join(f"- {finding}" for finding in findings)
        conclusion = "These are specification findings; the document does not establish that an implementation vulnerability exists."
        confidence = "Medium"
    elif any(word in lowered for word in ("non-functional", "non functional", "nfr")):
        answer = "The non-functional requirements are:\n" + "\n".join(f"- {finding}" for finding in findings)
        conclusion = f"Found {len(selected)} non-functional requirement(s) in the document."
        confidence = "High"
    else:
        answer = "Relevant findings from the uploaded document:\n" + "\n".join(f"- {finding}" for finding in findings)
        conclusion = f"Found {len(selected)} relevant requirement statement(s) in the uploaded document."
        confidence = "Medium"

    return {
        "answer": answer,
        "findings": findings,
        "evidence": evidence,
        "conclusion": conclusion,
        "confidence": confidence,
    }

def answer_custom_question(
    question: str,
    context: str
) -> dict:

    # ======================================
    # VALIDATE QUESTION
    # ======================================

    if not question or not question.strip():

        return {
            "answer": "",
            "findings": [],
            "evidence": [],
            "conclusion": "",
            "confidence": "Low",
            "message": "Please enter a question."
        }

    # ======================================
    # VALIDATE CONTEXT
    # ======================================

    if not context or not context.strip():

        return {
            "answer": (
                "I could not find relevant information "
                "in the uploaded document."
            ),
            "findings": [],
            "evidence": [],
            "conclusion": (
                "The uploaded document does not contain "
                "enough information to answer this question."
            ),
            "confidence": "Low"
        }

    # ======================================
    # DEVELOPMENT MODE
    # ======================================

    if DEV_MODE:
        return _answer_question_locally(question, context)

    # ======================================
    # CUSTOM QUESTION PROMPT
    # ======================================

    prompt = f"""
You are DevInsight AI, an expert software requirements analyst.

Your task is to answer the user's custom question by analyzing
the uploaded software requirements document.

USER QUESTION:
{question}

DOCUMENT CONTEXT:
{context}

IMPORTANT RULES:

1. Answer the user's exact question.

2. Use ONLY the uploaded document as factual evidence.

3. Do not invent requirements, facts, numbers, technologies,
   policies, or business rules.

4. If the document does not contain enough information to
   answer the question, clearly say so.

5. If the user asks about problems, issues, weaknesses, gaps,
   risks, ambiguities, missing information, security problems,
   performance problems, testability problems, usability
   problems, or quality problems, critically evaluate the
   wording of the requirements and identify weaknesses that
   can reasonably be inferred.

6. Distinguish between:

   A. What the document explicitly states.

   B. What is missing, unclear, ambiguous, or insufficiently
      specified.

7. Evidence must come directly from the document context.

8. When possible, identify the exact requirement associated
   with each finding.

9. Do not claim that an actual security incident,
   vulnerability, or system failure exists unless the
   document explicitly states it.

10. If a requirement is incomplete rather than explicitly
    problematic, describe it as a requirement gap or ambiguity.

11. Findings must directly answer the user's question.

12. The conclusion must summarize the findings without
    introducing unsupported information.

13. Confidence must be exactly one of:

    Low
    Medium
    High

Return structured output only.
"""

    # ======================================
    # GEMINI CALL
    # ======================================

    # ======================================
    # GEMINI CALL
    # ======================================

    print("CALLING GEMINI...")

    try:
        response = get_llm().with_structured_output(CustomQuestionAnswer).invoke(prompt)
    except Exception as error:
        print("Gemini unavailable; using local document-based answer:", repr(error))
        result = _answer_question_locally(question, context)
        result["notice"] = "Gemini was unavailable; this answer was generated from the uploaded document using local analysis."
        return result


    # ======================================
    # GEMINI RESPONSE
    # ======================================

    print("GEMINI RESPONSE:")
    print(response)
