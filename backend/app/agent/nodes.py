from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.agent.state import AgentState
from app.agent.prompts import SYSTEM_PROMPT_METRIC_SELECTION, SYSTEM_PROMPT_SQL_GEN, SYSTEM_PROMPT_ANALYSIS
from app.services.semantic_layer import SemanticLayerService
from app.services.sql_executor import SQLExecutor
from app.database import SessionLocal
from app.core.config import settings
import json

llm = ChatOpenAI(model="gpt-4", temperature=0, api_key=settings.OPENAI_API_KEY)

def get_semantic_layer():
    db = SessionLocal()
    return SemanticLayerService(db)

def node_parse_question(state: AgentState):
    """
    Step 1: Parse natural language to identify the Metric.
    """
    question = state["question"]
    sl = get_semantic_layer()
    metrics = sl.list_metrics()
    
    metrics_info = "\n".join([f"- {m.name}: {m.description}" for m in metrics])
    # Ideally fetch terms too
    
    prompt = SYSTEM_PROMPT_METRIC_SELECTION.format(
        metrics_info=metrics_info,
        terms_info="sales -> revenue" # Simplified for demo
    )
    
    response = llm.invoke([SystemMessage(content=prompt), HumanMessage(content=question)])
    parsed = json.loads(response.content)
    
    return {
        "metric_name": parsed.get("metric_name"),
        "analysis_intent": "trend" # simplifiction
    }

def node_generate_sql(state: AgentState):
    """
    Step 2: Generate SQL for the selected metric.
    """
    metric_name = state["metric_name"]
    sl = get_semantic_layer()
    metric = sl.get_metric(metric_name)
    
    if not metric:
        return {"sql_error": f"Metric '{metric_name}' not found."}

    prompt = SYSTEM_PROMPT_SQL_GEN.format(
        metric_name=metric.name,
        numerator_sql=metric.numerator_sql,
        denominator_sql=metric.denominator_sql,
        default_grain=metric.default_grain,
        schema_context="Table orders (id, amount, date), Table tasks (id, status, hours)", # Mocked context
        timeframe="Last 12 months", # Mocked parsing
        filters="None",
        groupby=metric.default_grain
    )
    
    response = llm.invoke([SystemMessage(content=prompt)])
    sql = response.content.replace("```sql", "").replace("```", "").strip()
    
    return {"sql_query": sql}

def node_execute_sql(state: AgentState):
    """
    Step 3: Execute the generated SQL.
    """
    sql = state["sql_query"]
    executor = SQLExecutor()
    
    if not executor.is_safe_read_only(sql):
        return {"sql_valid": False, "sql_error": "Unsafe SQL detected."}
        
    try:
        results = executor.execute_query(sql)
        if isinstance(results, dict) and "error" in results:
             return {"sql_valid": False, "sql_error": results["error"], "query_results": []}
        return {"sql_valid": True, "query_results": results}
    except Exception as e:
        return {"sql_valid": False, "sql_error": str(e)}

def node_analyze_results(state: AgentState):
    """
    Step 4: Analyze results and generate insight.
    """
    results = state.get("query_results", [])
    if not results:
        return {"final_response": "No data found or query failed. " + str(state.get("sql_error", ""))}
        
    prompt = SYSTEM_PROMPT_ANALYSIS.format(
        question=state["question"],
        metric_name=state["metric_name"],
        results_sample=str(results[:5]) # Limit tokens
    )
    
    response = llm.invoke([SystemMessage(content=prompt)])
    return {"final_response": response.content}
