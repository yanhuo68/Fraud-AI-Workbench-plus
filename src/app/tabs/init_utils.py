import streamlit as st
from pathlib import Path
import os
from rag_sql.sql_utils import run_sql_query, get_all_tables
from rag_sql.build_kb_index import build_vectorstore
from rag_sql.pkfk_detector import detect_primary_key, detect_foreign_keys

def initialize_system(DOCS_DIR, KB_OUTPUT_DIR):
    if "initial_sync_done" not in st.session_state:
        with st.status("🚀 Initializing Fraud Lab System...") as status:
            # 1. Sync State from Database
            db_path = Path(os.getenv("DB_PATH", "data/db/rag1.db"))
            if db_path.exists():
                status.write("Syncing database tables...")
                existing_tables = get_all_tables(db_path)
                for t in existing_tables:
                    if t not in st.session_state.uploaded_tables:
                        st.session_state.uploaded_tables[t] = f"docs/schema_{t}.md"
                    
                    if t not in st.session_state.table_dataframes:
                        try:
                            df_t, _ = run_sql_query(f"SELECT * FROM {t} LIMIT 1000")
                            st.session_state.table_dataframes[t] = df_t
                            if any(c.lower() in ["isfraud", "fraud", "class", "target", "fraudulent"] for c in df_t.columns):
                                st.session_state.csv_only_tables.add(t)
                        except:
                            pass

                # Update PK/FK mapping
                if existing_tables:
                    status.write("Analyzing table relationships (PK/FK)...")
                    primary_keys = {t: detect_primary_key(df_t) for t, df_t in st.session_state.table_dataframes.items()}
                    foreign_keys = detect_foreign_keys(st.session_state.table_dataframes, primary_keys)
                    for t in st.session_state.table_dataframes:
                        st.session_state.table_pkfk[t] = {
                            "primary_key": primary_keys.get(t),
                            "foreign_keys": [fk for fk in foreign_keys if fk[0] == t]
                        }

            # 2. Auto-Initialize KB
            index_path = Path(KB_OUTPUT_DIR) / "faiss_index"
            if not index_path.exists():
                status.write("Building Knowledge Base index...")
                try:
                    Path("data/uploads").mkdir(parents=True, exist_ok=True)
                    build_vectorstore(
                        docs_dir=Path(DOCS_DIR), 
                        out_dir=Path(KB_OUTPUT_DIR),
                        extra_docs_dirs=[Path("data/uploads")]
                    )
                except Exception as e:
                    st.error(f"Failed KB init: {e}")

            # 3. Initialize Agent Workflow
            if "langgraph_workflow" not in st.session_state:
                status.write("Setting up AI Agents...")
                try:
                    from agents.fraud_agent import build_fraud_graph
                    st.session_state["langgraph_workflow"] = {"Fraud Investigation Agent": build_fraud_graph()}
                except Exception as e:
                    st.error(f"Failed Agent init: {e}")

            status.update(label="✅ System Ready", state="complete", expanded=False)
            st.session_state.initial_sync_done = True
