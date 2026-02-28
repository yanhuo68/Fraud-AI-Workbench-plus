# agents/graph_visualizer.py

"""
Dynamic visualization utilities for LangGraph agent workflows.
Produces Mermaid diagram strings for Streamlit display.
"""

from typing import Dict, List
import json


def extract_graph_structure(graph) -> Dict:
    """
    Extracts nodes and edges from a LangGraph graph object.
    Works with CompiledStateGraph by calling get_graph() first.
    """
    # Handle CompiledStateGraph
    if hasattr(graph, 'get_graph'):
        drawable_graph = graph.get_graph()
    else:
        drawable_graph = graph
    
    nodes = list(drawable_graph.nodes.keys())

    edges = []
    # Check if edges is a dict or list
    if isinstance(drawable_graph.edges, dict):
        for from_node, to_nodes in drawable_graph.edges.items():
            for to_node in to_nodes:
                edges.append((from_node, to_node))
    else:
        # edges is a list of Edge objects
        for edge in drawable_graph.edges:
            edges.append((edge.source, edge.target))

    return {"nodes": nodes, "edges": edges}


def build_mermaid_diagram(nodes: List[str], edges: List[tuple], active_node: str = None) -> str:
    """
    Build a Mermaid diagram for LangGraph DAG.
    If active_node is provided, it will be highlighted with a different style.
    """
    mermaid = "flowchart TD\n"

    # Add nodes
    for n in nodes:
        safe = n.replace(" ", "_")
        if active_node and n == active_node:
            # Highlight active node with a different style
            mermaid += f'    {safe}["{n}"]:::active;\n'
        else:
            mermaid += f'    {safe}["{n}"];\n'

    # Add edges
    for a, b in edges:
        a_safe = a.replace(" ", "_")
        b_safe = b.replace(" ", "_")
        mermaid += f"    {a_safe} --> {b_safe};\n"

    # Add style for active node
    if active_node:
        mermaid += "    classDef active fill:#f9f,stroke:#333,stroke-width:4px;\n"

    return mermaid


def get_graph_mermaid(graph) -> str:
    """
    High-level wrapper that extracts structure + builds mermaid code.
    """
    structure = extract_graph_structure(graph)
    return build_mermaid_diagram(structure["nodes"], structure["edges"])
