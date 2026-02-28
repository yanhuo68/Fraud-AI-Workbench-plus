import streamlit as st
from agents.graph_visualizer import get_graph_mermaid, extract_graph_structure

def render_workflows_tab():
    st.header("🗺️ Agent Workflow Visualizer")

    if "langgraph_workflow" not in st.session_state or not st.session_state["langgraph_workflow"]:
        st.warning("No LangGraph graphs found.")
        return

    graphs = st.session_state["langgraph_workflow"]
    selected_graph_name = st.selectbox("Select workflow graph", list(graphs.keys()))
    graph = graphs[selected_graph_name]

    st.subheader(f"Workflow: **{selected_graph_name}**")
    mermaid_code = get_graph_mermaid(graph)

    st.markdown("### Diagram")
    st.markdown(f"```mermaid\n{mermaid_code}\n```")
    
    st.markdown("### 📥 Export Options")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button("⬇️ Mermaid Code", mermaid_code, f"{selected_graph_name}_workflow.mmd", "text/plain")
    
    with col2:
        if st.button("🖼️ Generate PNG"):
            try:
                import matplotlib.pyplot as plt
                import networkx as nx
                from io import BytesIO
                structure = extract_graph_structure(graph)
                G = nx.DiGraph()
                G.add_nodes_from(structure["nodes"])
                G.add_edges_from(structure["edges"])
                fig, ax = plt.subplots(figsize=(10, 6))
                nx.draw(G, nx.spring_layout(G), ax=ax, with_labels=True, node_color='lightblue', arrows=True)
                buf = BytesIO()
                plt.savefig(buf, format='png')
                buf.seek(0)
                st.download_button("⬇️ Download PNG", buf, f"{selected_graph_name}.png", "image/png")
            except Exception as e:
                st.error(f"Failed to generate PNG: {e}")

    with st.expander("🔍 Mermaid Source Code"):
        st.code(mermaid_code)
