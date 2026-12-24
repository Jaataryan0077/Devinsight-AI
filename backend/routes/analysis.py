from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.models.schemas import AnalysisRequest
from backend.services.pipeline_service import analyze_document
from backend.services.ingestion_service import process_and_store_document


router = APIRouter()

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...)
):
    submitted_name = (file.filename or "").replace("\\", "/")
    filename = Path(submitted_name).name
    if not filename or filename in {".", ".."}:
        raise HTTPException(status_code=400, detail="A valid PDF filename is required.")
    if Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    document_id = filename

    chunk_count = process_and_store_document(
        file_path=str(file_path),
        document_id=document_id
    )

    return {
        "filename": filename,
        "document_id": document_id,
        "content_type": file.content_type,
        "status": "uploaded_and_indexed",
        "chunks_created": chunk_count
    }


@router.post("/analyze")
async def analyze(request: AnalysisRequest):

    result = analyze_document(
        document_id=request.document_id,
        question=request.question
    )

    return result
