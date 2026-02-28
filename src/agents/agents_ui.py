# agents/agents_ui.py

"""
Agents UI module for Streamlit dashboard.
Provides agent console, workflow runners, logs, JSON breadcrumbs,
and full LangGraph interaction APIs.
"""

import streamlit as st
import json
from agents.llm_router import init_llm


# ---------------------------------------------------------
# Utility: Pretty JSON renderer
# ---------------------------------------------------------
from langchain_core.messages import BaseMessage

class AgentJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, BaseMessage):
            return {"type": obj.type, "content": obj.content}
        if hasattr(obj, "dict"):
            return obj.dict()
        if hasattr(obj, "json"):
             # Some objects might have a json method that returns a string
            try:
                return json.loads(obj.json())
            except:
                return str(obj)
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)

def pretty_json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False, cls=AgentJSONEncoder)


# ---------------------------------------------------------
# Agent UI Main Entry
# ---------------------------------------------------------
def render_agents_ui():
    st.header("🤖 Multi-Agent Console")

    # Check graph availability
    if "langgraph_workflow" not in st.session_state:
        st.warning("⚠️ No agent graphs have been loaded.")
        return

    graphs = st.session_state["langgraph_workflow"]

    # Select a workflow
    graph_name = st.selectbox("Select Workflow", list(graphs.keys()))
    graph = graphs[graph_name]

    st.write(f"### Workflow selected: **{graph_name}**")

    # ----------------------------------------------
    # User Input
    # ----------------------------------------------
    st.subheader("🧠 Ask Agents a Question")

    sample_questions = [
        "",
        "How many fraud transactions are there?",
        "What is the definition of 'bust-out' fraud?",
        "Find the user with the most transactions and check if their behavior matches any high-risk patterns.",
        "Analyze the trend of fraud over time.",
        "Are there any transactions > $10,000 that are flagged as fraud?"
    ]

    def update_query_input():
        if st.session_state.selected_sample_key:
            st.session_state.agent_query_input_area = st.session_state.selected_sample_key

    st.selectbox(
        "📝 Sample Questions (Optional)", 
        sample_questions,
        key="selected_sample_key",
        on_change=update_query_input
    )

    if "agent_query_input_area" not in st.session_state:
        st.session_state.agent_query_input_area = ""

    user_query = st.text_area(
        "Enter your query", 
        placeholder="e.g., 'Find fraud transactions for account XYZ'",
        key="agent_query_input_area"
    )
    
    # Sync text area changes back to session state variable if needed, 
    # but 'value' argument handles the display. 
    # To allow editing, we should rely on the widget's return value 'user_query'.

    from agents.llm_router import get_available_llms
    col_llm, col_llm_ref = st.columns([4, 1])
    with col_llm:
        selected_llm = st.selectbox(
            "LLM Model",
            st.session_state.get("available_llms", []),
            key="agents_llm_select"
        )
    with col_llm_ref:
        st.write("") # padding
        if st.button("🔄 Scan Local LLM", key="btn_scan_agents_llm", help="Scan for local LLMs (Ollama/LM Studio)"):
            with st.spinner("Scanning..."):
                st.session_state["available_llms"] = get_available_llms(include_local=True)
                st.rerun()

    run_button = st.button("🚀 Run Agents")

    # Execution state
    if "agent_runs" not in st.session_state:
        st.session_state.agent_runs = []

    # ----------------------------------------------
    # Run Workflow
    # ----------------------------------------------
    if run_button and user_query.strip():
        st.info("Running workflow...")
        llm = init_llm(selected_llm)

        with st.spinner("Executing agents…"):
            # Execute graph
            result, trace = execute_graph_with_trace(graph, user_query, llm)
            
            # Prepare run record
            run_entry = {
                "query": user_query,
                "result": result,
                "trace": trace,
                "exception": result.get("exception") if "error" in result else None
            }
            
            if "error" in result:
                st.error("Agent workflow failed with an exception.")

            st.session_state.agent_runs.append(run_entry)

        st.success("Agent workflow completed.")

    # ----------------------------------------------
    # Show run history
    # ----------------------------------------------
    st.subheader("📜 Agent Run History")

    if not st.session_state.agent_runs:
        st.info("No runs yet.")
        return

    for idx, run in enumerate(st.session_state.agent_runs[::-1]):
        st.markdown(f"### Run #{len(st.session_state.agent_runs)-idx}")
        st.write(f"**Query:** {run['query']}")

        with st.expander("🟦 Final Result"):
            st.json(run["result"])

        with st.expander("🔍 Execution Trace (Raw JSON)"):
            st.code(pretty_json(run["trace"]))
        if run["exception"]:
            st.warning("⚠️ Error occurred in this run.")

            with st.expander("🔴 Error Inspector"):
                from agents.error_inspector import render_error_inspector
                render_error_inspector(run["exception"])



# ---------------------------------------------------------
# Graph Execution + Trace Capture
# ---------------------------------------------------------
def execute_graph_with_trace(graph, query, llm):
    """
    Executes the LangGraph workflow step-by-step and captures full trace logs.
    """

    trace = []
    state = {"input": query, "llm": llm}

    # A simplified execution loop (works with typical LangGraph DAGs)
    # If using LCEL pipelines, adjust for actual input/output names.
    pending = [node for node in graph.nodes if graph.is_entry_point(node)]

    visited = set()

    while pending:
        node = pending.pop(0)
        visited.add(node)

        node_fn = graph.nodes[node].get("callable", None)
        if node_fn is None:
            output = {"error": "Node has no callable"}
        else:
            output = node_fn(state)

        # Capture execution trace
        trace.append({
            "node": node,
            "input": state.copy(),
            "output": output
        })

        # Update state with node output
        if isinstance(output, dict):
            state.update(output)
        else:
            state["last_output"] = output

        # Add next nodes
        if node in graph.edges:
            for nxt in graph.edges[node]:
                if nxt not in visited:
                    pending.append(nxt)

    return state, trace

from agents.error_inspector import capture_exception, annotate_trace_with_error


from langchain_core.messages import HumanMessage

def execute_graph_with_trace(graph, query, llm):
    """
    Executes the LangGraph workflow using .stream() to handle cycles and conditional edges.
    Captures the trace for UI visualization.
    """
    trace = []
    
    # Construct initial state compatible with ReAct agent (expects 'messages')
    # and our custom schema (might expect 'input'/'llm')
    initial_state = {
        "input": query,
        "messages": [HumanMessage(content=query)],
        "llm": llm,
        "remaining_steps": 25
    }

    try:
        # Use stream to execute the graph
        # stream_mode="updates" yields the output of each node as it finishes
        current_state = initial_state.copy()
        
        # We iterate through the stream
        for step in graph.stream(initial_state, stream_mode="updates"):
            for node_name, output in step.items():
                # Capture trace
                trace.append({
                    "node": node_name,
                    "input": current_state.copy(), # Approximate state before update
                    "output": output
                })
                
                # Update our local view of state
                if isinstance(output, dict):
                    current_state.update(output)
                # Note: For 'messages', the update might be an append, but here we just merge dicts.
                # In a real app, we might want to fetch the full state from the graph if possible,
                # but stream_mode="values" gives full state.
                # Let's stick to updates for trace, it's cleaner for the UI.

        # The final state is what we have accumulated (or close to it)
        # For the UI result, we usually want the last message or specific key
        
        # If it's a ReAct agent, the final answer is usually in the last message
        # or we can return the whole state.
        return current_state, trace

    except Exception as e:
        from agents.error_inspector import capture_exception, annotate_trace_with_error
        error_obj = capture_exception("unknown_node", e)
        annotate_trace_with_error(trace, error_obj)
        return {"error": True, "exception": error_obj}, trace
