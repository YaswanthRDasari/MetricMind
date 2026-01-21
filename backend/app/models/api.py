from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    
class ChatResponse(BaseModel):
    response: str
    sql: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None
    chart_config: Optional[Dict[str, Any]] = None
    investigation_steps: Optional[List[str]] = None
    evidence: Optional[List[Dict[str, Any]]] = None

class MetricCreate(BaseModel):
    name: str
    description: str
    numerator_sql: str
    denominator_sql: Optional[str] = None
    filters_json: Optional[str] = "[]"
    time_column: Optional[str] = None
    default_grain: Optional[str] = "month"

class MetricRead(MetricCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
