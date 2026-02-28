# agents/tools.py
from langchain_core.tools import tool
from rag_sql.sql_utils import run_sql_query
from rag_sql.knowledge_base import answer_kb_question
import streamlit as st

@tool
def query_fraud_database(query: str) -> str:
    """
    Executes a SQL query against the fraud detection database.
    Use this tool to answer questions about data facts, counts, averages, or specific transactions.
    Input should be a valid SQL query (SQLite).
    """
    try:
        df, columns = run_sql_query(query)
        if df.empty:
            return "Query executed successfully but returned no results."
        return df.to_markdown(index=False)
    except Exception as e:
        return f"SQL Error: {str(e)}"

@tool
def consult_knowledge_base(question: str) -> str:
    """
    Searches the fraud knowledge base (policies, definitions, rules) for an answer.
    Use this tool for conceptual questions, definitions of fraud types, or policy inquiries.
    Input should be a natural language question.
    """
    try:
        # We use a default LLM ID here, or we could pass it in context if needed.
        # For simplicity, we'll use a default or try to get it from session state if possible,
        # but tools are stateless. We'll let answer_kb_question handle the LLM init.
        # We'll use a safe default like 'openai:gpt-4o-mini' or 'ollama:llama3' if not specified,
        # but answer_kb_question requires an llm_id.
        
        # Let's try to grab the preferred LLM from session state if available, else default.
        llm_id = "openai:gpt-4o-mini" 
        if "available_llms" in st.session_state and st.session_state.available_llms:
             llm_id = st.session_state.available_llms[0] # Default to first available
             
        return answer_kb_question(question, llm_id=llm_id)
    except Exception as e:
        return f"KB Error: {str(e)}"
