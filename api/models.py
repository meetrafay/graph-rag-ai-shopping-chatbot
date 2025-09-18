from pydantic import BaseModel
from typing import Optional, List, Dict

class ChatRequest(BaseModel):
    query: str
    session_id: str

class ChatResponse(BaseModel):
    response: str

class ErrorResponse(BaseModel):
    success: bool = False
    error: str