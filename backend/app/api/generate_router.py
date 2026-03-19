from fastapi import APIRouter, HTTPException
from app.models.schemas import GenerateRequest
from app.services.generation_service import generate_test_cases

router = APIRouter()

@router.post("/generate")
async def generate_tests(request: GenerateRequest):
    try:
        result = generate_test_cases(request.query)
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")