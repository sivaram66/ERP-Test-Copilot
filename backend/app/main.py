from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

# Import our modular routers
from app.api.document_router import router as document_router
from app.api.generate_router import router as generate_router
from app.api.chat_router import router as chat_router
from app.db.database import engine, Base
from app.api.auth_router import router as auth_router


Base.metadata.create_all(bind=engine)
app = FastAPI(title="ERP Test Copilot API", version="1.0.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],
)

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# Register the routes 
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(document_router, prefix="/api", tags=["Document Processing"])
app.include_router(generate_router, prefix="/api", tags=["AI Generation"])
app.include_router(chat_router, prefix="/api", tags=["AI Chat"])

@app.get("/")
async def root():
    return {"status": "success", "message": "ERP Test Copilot API is running cleanly!"}