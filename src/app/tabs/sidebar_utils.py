import streamlit as st
from pathlib import Path
import os
import shutil
from rag_sql.sql_utils import get_all_tables
from rag_sql.build_kb_index import build_vectorstore

def render_sidebar(DOCS_DIR, KB_OUTPUT_DIR, UPLOAD_DIR):
    st.sidebar.title("Configuration")
    
    with st.sidebar.expander("🔑 API Keys", expanded=False):
        st.text_input("OpenAI API Key", type="password", key="sidebar_openai_key", help="Overrides host OPENAI_API_KEY")
        st.text_input("DeepSeek API Key", type="password", key="sidebar_deepseek_key", help="Overrides host DEEPSEEK_API_KEY")
        st.text_input("Google API Key", type="password", key="sidebar_google_key", help="Overrides host GOOGLE_API_KEY")
        st.text_input("Anthropic API Key", type="password", key="sidebar_anthropic_key", help="Overrides host ANTHROPIC_API_KEY")
        st.caption("⚠️ **Notice**: Keys provided here are session-based.")

    with st.sidebar.expander("🌐 Offline / Local Mode", expanded=True):
        offline_mode = st.toggle(
            "Enable Full Offline Mode",
            value=st.session_state.get("offline_mode", False),
            help="Switches LLMs and Embeddings to local providers (Ollama/LM Studio)."
        )
        st.session_state["offline_mode"] = offline_mode
        
        if offline_mode:
            st.info("🔌 Local providers selected. Ensure Ollama/LM Studio is running.")
            if not st.session_state.get("selected_embedding_model", "").startswith("local_"):
                st.session_state["selected_embedding_model"] = "local_ollama:nomic-embed-text"
        
        st.session_state["selected_embedding_model"] = st.selectbox(
            "Embedding Model (for RAG)",
            st.session_state.get("available_embeddings", []),
            index=st.session_state.get("available_embeddings", []).index(st.session_state.get("selected_embedding_model", "openai:text-embedding-3-small")) if st.session_state.get("selected_embedding_model") in st.session_state.get("available_embeddings", []) else 0,
        )

    kb_index_path = Path("data/kb/faiss_index")
    if not kb_index_path.exists():
        st.sidebar.warning("⚠️ **KB Index Missing**\nPlanning & RAG features may fail.")
    elif st.session_state.get("offline_mode") and "local" not in st.session_state.get("selected_embedding_model", ""):
        st.sidebar.warning("⚠️ **Cloud Index in Offline Mode**\nRebuild index with local model.")

    st.sidebar.title("Tools")
    if st.sidebar.button("🔄 Rebuild KB Index"):
        with st.spinner("Rebuilding index..."):
            try:
                build_vectorstore(docs_dir=Path(DOCS_DIR), out_dir=Path(KB_OUTPUT_DIR), extra_docs_dirs=[UPLOAD_DIR])
                st.sidebar.success("Index rebuilt!")
            except Exception as e:
                st.sidebar.error(f"Failed: {e}")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Cleanup")

    if st.sidebar.button("🗑️ Delete Uploaded Files"):
        if UPLOAD_DIR.exists():
            shutil.rmtree(UPLOAD_DIR)
            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            st.sidebar.success("Deleted uploads.")

    if st.sidebar.button("🧹 Clean Database"):
        db_path = Path(os.getenv("DB_PATH", "data/db/rag1.db"))
        if db_path.exists():
            try:
                os.remove(db_path)
                st.sidebar.success("Database deleted.")
                st.session_state.uploaded_tables = {}
                st.session_state.table_dataframes = {}
                st.session_state.table_pkfk = {}
            except Exception as e:
                st.sidebar.error(f"Failed: {e}")

    st.sidebar.markdown("---")
    with st.sidebar.expander("📚 Help & Documentation", expanded=False):
        help_docs = {
            "Select a document...": None,
            "📖 User Manual": "documentation/user_manual/SENTINEL_USER_MANUAL.md",
            "🔌 Local LLM Guide": "documentation/design/LOCAL_LLM_GUIDE.md",
            "🧱 Technical Design": "documentation/design/SENTINEL_TECHNICAL_DESIGN.md",
            "🐋 Docker Deployment": "documentation/design/DOCKER_DEPLOYMENT.md",
            "🧪 Testing Strategy": "documentation/design/TESTING.md",
            "🏠 README.md": "README.md"
        }
        
        selected_doc = st.sidebar.selectbox(
            "View Document",
            options=list(help_docs.keys()),
            key="help_doc_selector",
            help="Select a manual to read it in the main view."
        )
        
        if selected_doc != "Select a document...":
            st.session_state["active_help_path"] = help_docs[selected_doc]
            st.session_state["show_help"] = True
        else:
            st.session_state["show_help"] = False
