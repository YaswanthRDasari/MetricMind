"""Clarify node – returns a clarification question to the user."""
from __future__ import annotations
from agent.state import AgentState


def clarify(state: AgentState) -> AgentState:
    """This node is a pass-through; the clarification question was set upstream."""
    return {
        **state,
        "status": "clarifying",
    }
