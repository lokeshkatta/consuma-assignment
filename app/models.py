import uuid
from sqlalchemy import Column, String, JSON
from .database import Base

class RequestLog(Base):
    __tablename__ = "requests"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    status = Column(String, default="PENDING")
    payload = Column(JSON)
    result = Column(JSON)
    error_details = Column(String)