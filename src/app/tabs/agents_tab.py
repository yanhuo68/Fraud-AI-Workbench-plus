import streamlit as st
from agents.agents_ui import render_agents_ui
from agents.execution_player import render_execution_player

def render_agents_tab():
    st.header("🤖 Multi-Agent Fraud Investigation")
    with st.container():
        render_agents_ui()

    st.markdown("---")
    st.header("🎞️ Agent Execution Player")

    if "agent_runs" in st.session_state and st.session_state.agent_runs:
        last_run = st.session_state.agent_runs[-1]
        trace = last_run["trace"]
        if "langgraph_workflow" in st.session_state and st.session_state["langgraph_workflow"]:
            graph_key = list(st.session_state["langgraph_workflow"].keys())[0]
            render_execution_player(
                graph=st.session_state["langgraph_workflow"][graph_key],
                trace=trace
            )
    else:
        st.info("Run an agent workflow first to enable playback.")
