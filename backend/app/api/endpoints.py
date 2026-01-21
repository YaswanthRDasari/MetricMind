from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.api import ChatRequest, ChatResponse, MetricCreate, MetricRead
from app.services.semantic_layer import SemanticLayerService
from app.agent.graph import agent_app

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main entry point for the BI Agent.
    """
    inputs = {
        "question": request.message, 
        "session_id": request.session_id or "default",
        "user_id": "user"
    }
    
    # Run LangGraph
    result = await agent_app.ainvoke(inputs)
    
    return ChatResponse(
        response=result.get("final_response", "I'm not sure."),
        sql=result.get("sql_query"),
        data=result.get("query_results"),
        evidence=result.get("evidence_queries")
    )

@router.get("/metrics", response_model=List[MetricRead])
def list_metrics(db: Session = Depends(get_db)):
    sl = SemanticLayerService(db)
    return sl.list_metrics()

@router.post("/metrics", response_model=MetricCreate)
def create_metric(metric: MetricCreate, db: Session = Depends(get_db)):
    sl = SemanticLayerService(db)
    # Check if exists
    if sl.get_metric(metric.name):
        raise HTTPException(status_code=400, detail="Metric already exists")
    return sl.create_metric(metric)
