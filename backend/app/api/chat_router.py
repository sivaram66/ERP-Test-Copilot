from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest
from app.services.generation_service import chat_with_docs

router = APIRouter()

@router.post("/chat")
async def chat_document(request: ChatRequest):
    try:
        answer = chat_with_docs(request.query)
        return {"status": "success", "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")