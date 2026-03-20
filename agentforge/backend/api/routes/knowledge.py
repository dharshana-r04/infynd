from fastapi import APIRouter, UploadFile

from backend.core.rag.ingestion import ingest_document


router = APIRouter(prefix="/agents", tags=["knowledge"])


@router.post("/{agent_id}/knowledge")
async def upload_knowledge(agent_id: str, file: UploadFile) -> dict:
    content = (await file.read()).decode("utf-8", errors="ignore")
    return ingest_document(agent_id, file.filename or "uploaded.txt", content)
