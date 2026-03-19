from sqlalchemy import Column, Integer, String, Date
from app.db.database import Base
from datetime import date

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    company = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    # Tracking for your 5-requests-a-day limit!
    daily_queries_used = Column(Integer, default=0)
    last_query_date = Column(Date, default=date.today)