from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import (
    node_parse_question,
    node_generate_sql,
    node_execute_sql,
    node_analyze_results
)

workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("parse_question", node_parse_question)
workflow.add_node("generate_sql", node_generate_sql)
workflow.add_node("execute_sql", node_execute_sql)
workflow.add_node("analyze_results", node_analyze_results)

# Define Edges
workflow.set_entry_point("parse_question")
workflow.add_edge("parse_question", "generate_sql")
workflow.add_edge("generate_sql", "execute_sql")

def check_execution_status(state: AgentState):
    if state.get("sql_valid", True) and not state.get("sql_error"):
        return "analyze_results"
    else:
        # If SQL failed, maybe loop back or end (simple: end)
        return END

workflow.add_conditional_edges(
    "execute_sql",
    check_execution_status,
    {
        "analyze_results": "analyze_results",
        END: END
    }
)

workflow.add_edge("analyze_results", END)

# Compile
agent_app = workflow.compile()
