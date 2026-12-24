from backend.services.vector_service import vector_store
from backend.services.requirement_service import extract_requirements
from backend.services.ai_service import (
    analyze_all_requirements,
    answer_custom_question
)
from backend.services.conflict_service import detect_conflicts
from backend.services.testcase_service import generate_test_cases


# ============================================================
# Retrieve Document Context
# ============================================================

def get_document_context(document_id: str, question: str = "") -> str:
    """
    Retrieve relevant chunks belonging only to the requested
    document.
    """

    retriever = vector_store.as_retriever(
        search_kwargs={
            "k": 100,
            "filter": {
                "document_id": document_id
            }
        }
    )

    search_query = question if question else "software requirements"

    documents = retriever.invoke(search_query)

    return "\n".join(
        f"[{document.metadata.get('requirement_id')}] {document.page_content}"
        if document.metadata.get("requirement_id")
        else document.page_content
        for document in documents
    )


# ============================================================
# Complete Document Analysis
# ============================================================

def analyze_document(
    document_id: str,
    question: str
) -> dict:

    # --------------------------------------------------------
    # 1. Retrieve context relevant to user's question
    # --------------------------------------------------------

    context = get_document_context(
        document_id=document_id,
        question=question
    )

    if not context:
        return {
            "document_id": document_id,
            "question": question,
            "answer": {
                "summary": "No relevant content was found in the document.",
                "details": [],
                "recommendations": []
            },
            "requirements": [],
            "analysis": {
                "issues": [],
                "quality_score": {
                    "overall_score": 0,
                    "ambiguity_score": 0,
                    "completeness_score": 0,
                    "testability_score": 0,
                    "security_score": 0,
                    "clarity_score": 0
                }
            },
            "conflicts": [],
            "test_cases": [],
            "message": "No relevant document content found."
        }

    # --------------------------------------------------------
    # 2. Answer user's CUSTOM QUESTION
    # --------------------------------------------------------

    custom_answer = answer_custom_question(
        question=question,
        context=context
    )

    # --------------------------------------------------------
    # 3. Extract requirements
    #
    # This is still useful for the dashboard.
    # --------------------------------------------------------

    requirements = extract_requirements(
        context
    )

    # --------------------------------------------------------
    # 4. Analyze requirements
    #
    # This provides the general document-quality dashboard.
    # --------------------------------------------------------

    analysis_result = analyze_all_requirements(
        requirements,
        document_id
    )

    # --------------------------------------------------------
    # 5. Detect conflicts
    # --------------------------------------------------------

    conflicts = detect_conflicts(
        requirements
    )

    # --------------------------------------------------------
    # 6. Generate test cases
    # --------------------------------------------------------

    test_cases = generate_test_cases(
        requirements
    )

    # --------------------------------------------------------
    # 7. Return both:
    #
    #    A. Custom answer
    #    B. Complete document analysis
    # --------------------------------------------------------

    return {
        "document_id": document_id,
        "question": question,

        "answer": custom_answer,

        "requirements": requirements,

        "analysis": analysis_result,

        "conflicts": conflicts,

        "test_cases": test_cases
    }
