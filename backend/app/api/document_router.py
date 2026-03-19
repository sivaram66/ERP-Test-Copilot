from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil
from app.models.schemas import ProcessRequest
from app.services.rag_service import process_and_embed_pdf

router = APIRouter()
UPLOAD_DIR = "data"

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {"status": "success", "filename": file.filename, "message": "File uploaded successfully."}

@router.post("/process")
async def process_document(request: ProcessRequest):
    try:
        result = process_and_embed_pdf(request.filename)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")