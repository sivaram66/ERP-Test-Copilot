import os
import jwt
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from pydantic import BaseModel

from app.db.database import get_db
from app.db.models import User

router = APIRouter()

# Setup password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("JWT_SECRET", "fallback_secret")

# --- Pydantic Schemas for Validation ---
class UserCreate(BaseModel):
    full_name: str
    company: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

# --- ENDPOINTS ---
@router.post("/signup")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # 1. Check if user already exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 2. Hash the password and save to Neon DB
    hashed_password = pwd_context.hash(user.password)
    new_user = User(
        full_name=user.full_name, 
        company=user.company, 
        email=user.email, 
        hashed_password=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully"}

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    # 1. Find user in DB
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # 2. Create a secure JWT session token (Expires in 24 hours)
    expire = datetime.utcnow() + timedelta(hours=24)
    token_data = {"sub": db_user.email, "exp": expire}
    token = jwt.encode(token_data, SECRET_KEY, algorithm="HS256")
    
    return {"access_token": token, "token_type": "bearer"}