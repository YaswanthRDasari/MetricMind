from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    question: str
    user_id: str
    session_id: str
    
    # Analysis State
    metric_name: Optional[str]
    time_grain: Optional[str]
    filters: Dict[str, Any]
    analysis_intent: Optional[str] # "trend", "breakdown", "root_cause"
    
    # Execution State
    sql_query: Optional[str]
    sql_valid: bool
    sql_error: Optional[str]
    query_results: Optional[List[Dict[str, Any]]]
    
    # Workflow State
    needs_clarification: bool
    clarification_question: Optional[str]
    messages: Annotated[List[BaseMessage], operator.add]
    
    # Output
    final_response: Optional[str]
    evidence_queries: List[Dict[str, Any]] # For "Why" questions
