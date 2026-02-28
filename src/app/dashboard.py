# dashboard.py
"""
Main Streamlit Dashboard - Modular Version
"""
import sys
import os
from pathlib import Path
import streamlit as st
import time
from dotenv import load_dotenv

# Set page config FIRST
st.set_page_config(
    page_title="Sentinel Fraud AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv()

# Constants
DOCS_DIR = os.getenv("DOCS_DIR", "docs")
KB_OUTPUT_DIR = os.getenv("KB_OUTPUT_DIR", "data/kb")
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Load Custom CSS
styles_path = Path(__file__).parent / "static" / "styles.css"
if styles_path.exists():
    with open(styles_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Add src to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

# Import modular components
from app.tabs.init_utils import initialize_system
from app.tabs.sidebar_utils import render_sidebar
from app.tabs.intro_tab import render_introduction_tab
from app.tabs.upload_tab import render_upload_tab
from app.tabs.ml_dashboard import render_ml_dashboard_tab
from app.tabs.sql_rag_tab import render_sql_rag_tab
from app.tabs.kb_chat_tab import render_kb_chat_tab
from app.tabs.agents_tab import render_agents_tab
from app.tabs.workflows_tab import render_workflows_tab
from app.tabs.erd_tab import render_erd_tab
from ml.compare_models import run_model_comparison
from agents.llm_router import get_available_llms, get_available_embeddings

# ---------------------------------------------------------
#  Session State Initialization
# ---------------------------------------------------------
if "uploaded_tables" not in st.session_state:
    st.session_state.uploaded_tables = {}
if "csv_only_tables" not in st.session_state:
    st.session_state.csv_only_tables = set()
if "table_dataframes" not in st.session_state:
    st.session_state.table_dataframes = {}
if "table_pkfk" not in st.session_state:
    st.session_state.table_pkfk = {}
if "available_llms" not in st.session_state:
    st.session_state["available_llms"] = get_available_llms(include_local=True)
if "available_embeddings" not in st.session_state:
    st.session_state["available_embeddings"] = get_available_embeddings()
if "selected_embedding_model" not in st.session_state:
    st.session_state["selected_embedding_model"] = "openai:text-embedding-3-small"

# ---------------------------------------------------------
#  Branding & Sidebar Logo
# ---------------------------------------------------------
st.sidebar.markdown("""
<div style='text-align: center; padding-bottom: 20px;'>
    <h1 style='color: #1E3A8A; margin-bottom: 0;'>🛡️ SENTINEL</h1>
    <p style='font-size: 0.8rem; letter-spacing: 0.1em; color: #9CA3AF;'>FRAUD AI WORKBENCH | v1.1.0</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
#  Sidebar Navigation (Responsive First)
# ---------------------------------------------------------
def reset_help():
    st.session_state["show_help"] = False
    if "help_doc_selector" in st.session_state:
        st.session_state["help_doc_selector"] = "Select a document..."

st.sidebar.title("Navigation")
selected_page = st.sidebar.radio(
    "Go to",
    [
        "🏠 Introduction",
        "📁 Upload Data",
        "📈 ML Dashboard",
        "📊 Model Comparison",
        "🧠 SQL RAG",
        "📚 KB Chat",
        "🤖 Agents",
        "🗺️ Workflows",
        "🤖 ERD Diagram",
    ],
    on_change=reset_help
)

# Render Sidebar Utilities (Keys, Tools, Cleanup)
render_sidebar(DOCS_DIR, KB_OUTPUT_DIR, UPLOAD_DIR)

# ---------------------------------------------------------
#  System Initialization (Cold Start Guard)
# ---------------------------------------------------------
initialize_system(DOCS_DIR, KB_OUTPUT_DIR)

# ---------------------------------------------------------
#  Main Application Router
# ---------------------------------------------------------
# Hero Header
st.markdown("""
<div style='background: #FFFFFF; padding: 25px; border-radius: 12px; border: 1px solid rgba(0, 0, 0, 0.08); box-shadow: 0 2px 4px rgba(0,0,0,0.02); margin-bottom: 25px;'>
    <h1 style='margin: 0; font-size: 2rem; color: #111827;'>🚀 Sentinel Fraud AI Workbench</h1>
    <p style='margin: 5px 0 0 0; color: #6B7280;'>Enterprise-Grade Intelligence | Multi-Agent Surveillance | RAG-Enhanced Investigation</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.get("show_help") and st.session_state.get("active_help_path"):
    doc_path = Path(st.session_state["active_help_path"])
    if doc_path.exists():
        st.markdown("---")
        st.markdown(f"### 📖 Documentation: `{doc_path.name}`")
        with open(doc_path, "r", encoding="utf-8") as f:
            st.markdown(f.read())
        if st.button("Close Documentation"):
            st.session_state["show_help"] = False
            st.rerun()
    else:
        st.error(f"Document not found: `{doc_path}`")
elif selected_page == "🏠 Introduction":
    render_introduction_tab()

elif selected_page == "📁 Upload Data":
    render_upload_tab(UPLOAD_DIR)

elif selected_page == "📈 ML Dashboard":
    render_ml_dashboard_tab()

elif selected_page == "📊 Model Comparison":
    with st.container():
        run_model_comparison()

elif selected_page == "🧠 SQL RAG":
    render_sql_rag_tab()

elif selected_page == "📚 KB Chat":
    render_kb_chat_tab()

elif selected_page == "🤖 Agents":
    render_agents_tab()

elif selected_page == "🗺️ Workflows":
    render_workflows_tab()

elif selected_page == "🤖 ERD Diagram":
    render_erd_tab()

# Global Footer
st.markdown("""
<div class='custom-footer'>
    Sentinel Fraud AI v1.1.0 | System Status: <span style='color: #10B981;'>Online</span> | Built with Streamlit & LangGraph
</div>
""", unsafe_allow_html=True)
