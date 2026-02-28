# agents/fraud_agent.py

from langgraph.prebuilt import create_react_agent
from agents.tools import query_fraud_database, consult_knowledge_base
from agents.llm_router import init_llm
import streamlit as st
from typing import TypedDict, Any, List, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    input: str
    llm: Any
    remaining_steps: int

def build_fraud_graph():
    """
    Builds a ReAct agent with access to SQL and RAG tools.
    """
    # 1. Define Tools
    tools = [query_fraud_database, consult_knowledge_base]

    # 2. Initialize LLM
    llm_id = "openai:gpt-4o" # Default
    if "available_llms" in st.session_state and st.session_state.available_llms:
        if "openai:gpt-4o" in st.session_state.available_llms:
            llm_id = "openai:gpt-4o"
        else:
            llm_id = st.session_state.available_llms[0]

    llm = init_llm(llm_id)

    # 3. Create Agent with custom state schema to accept 'input' and 'llm' from UI
    graph = create_react_agent(llm, tools=tools, state_schema=AgentState)
    
    return graph
