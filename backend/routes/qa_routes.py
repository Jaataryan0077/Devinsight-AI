from fastapi import APIRouter, HTTPException

from backend.models.schemas import AnalysisRequest
from backend.services.ai_service import answer_custom_question
from backend.services.pipeline_service import get_document_context

router = APIRouter()


@router.post("/ask")
async def ask_question(request: AnalysisRequest):

    if not request.document_id:
        raise HTTPException(
            status_code=400,
            detail="Document ID is required."
        )

    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        context = get_document_context(
            document_id=request.document_id,
            question=request.question.strip(),
        )
        result = answer_custom_question(
            question=request.question.strip(),
            context=context,
        )

        print("ASK RESULT:", result)

        if result is None:
            raise HTTPException(
                status_code=500,
                detail="answer_custom_question returned None."
            )

        return result

    except Exception as e:
        print("ASK ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
