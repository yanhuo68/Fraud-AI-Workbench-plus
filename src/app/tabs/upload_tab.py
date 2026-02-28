import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import os
import shutil

def render_upload_tab(UPLOAD_DIR):
    st.header("📁 Upload Dataset (Dynamic Table Mode)")

    # Upload mode selection
    upload_mode = st.radio(
        "Upload Mode",
        ["Single CSV File", "Directory (Multiple CSVs)", "SQL File (.sql)", "Direct SQL Entry"],
        help="Choose 'SQL File' or 'Direct SQL Entry' to run custom database scripts"
    )

    if upload_mode == "Single CSV File":
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"], accept_multiple_files=False)

        if uploaded_file is not None:
            # Security: Check file size (limit to 400MB)
            if uploaded_file.size > 400 * 1024 * 1024:
                st.error("File too large. Maximum size is 400MB.")
            else:
                # Save to UPLOAD_DIR
                file_path = UPLOAD_DIR / uploaded_file.name
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                st.success("CSV uploaded successfully!")
                df = pd.read_csv(file_path)
                st.session_state.uploaded_df = df
                st.dataframe(df.head())

                # Automatically Index Rows for RAG
                with st.spinner("Importing into database & rebuilding Knowledge Base..."):
                    table_name = ingest_uploaded_csv_dynamic(df, filename, index_rows=True)
                    from rag_sql.knowledge_base import build_vectorstore
                    build_vectorstore()

                # Register table in session
                st.session_state.uploaded_tables[table_name] = f"docs/schema_{table_name}.md"
                st.session_state.csv_only_tables.add(table_name)
                
                # Reset stale analysis samples
                st.session_state.pop("sql_rag_samples", None)

                st.success(f"✅ Data imported and Knowledge Base synchronized (Table: `{table_name}`)")
                st.json(st.session_state.uploaded_tables)

    elif upload_mode == "Directory (Multiple CSVs)":
        st.subheader("📂 Import Multiple CSVs")
        
        st.markdown("**Option 1: Upload multiple files** (Select all CSV files from your folder)")
        
        st.info("""
        **How to select multiple files:**
        - **Windows/Linux**: Hold `Ctrl` and click each file, OR click first file, hold `Shift`, click last file
        - **Mac**: Hold `Cmd` (⌘) and click each file, OR click first file, hold `Shift`, click last file
        - **Select All**: Press `Ctrl+A` (Windows/Linux) or `Cmd+A` (Mac) to select all files in the folder
        """)
        
        uploaded_csv_files = st.file_uploader(
            "Select CSV files to import",
            type=["csv"],
            accept_multiple_files=True,
            help="Click 'Browse files' and use Ctrl/Cmd+Click to select multiple files, or Shift+Click to select a range.",
            key="multi_csv_uploader"
        )
        
        if uploaded_csv_files:
            st.info(f"📁 Selected {len(uploaded_csv_files)} file(s)")
            
            # Show file list
            with st.expander("View selected files"):
                for f in uploaded_csv_files:
                    st.write(f"- {f.name}")
        
        st.markdown("**Option 2: Scan a local directory** (Enter path to scan for CSVs)")
        
        directory_path = st.text_input(
            "Directory Path",
            placeholder="/path/to/your/csv/folder",
            help="Enter the full path to a directory containing CSV files. Subdirectories will be scanned recursively."
        )
        
        include_subdirs = st.checkbox("Include subdirectories", value=True)
        index_rows = st.checkbox("Index Data in Knowledge Base (Vector Store)", value=False, help="If checked, rows will be searchable via RAG. Recommended only for small datasets.")
        
        if st.button("🚀 Import CSVs"):
            from rag_sql.data_ingestion import ingest_uploaded_csv_dynamic
            
            imported_tables = []
            failed_files = []
            
            # Process uploaded files first
            if uploaded_csv_files:
                st.info(f"Importing {len(uploaded_csv_files)} uploaded file(s)...")
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for idx, uploaded_file in enumerate(uploaded_csv_files):
                    try:
                        status_text.text(f"Importing {uploaded_file.name}...")
                        
                        # Save to UPLOAD_DIR
                        file_path = UPLOAD_DIR / uploaded_file.name
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Read CSV
                        p_df = pd.read_csv(file_path)
                        
                        # Import to database
                        table_name = ingest_uploaded_csv_dynamic(p_df, uploaded_file.name, index_rows=True)
                        
                        # Register table in session
                        st.session_state.uploaded_tables[table_name] = f"docs/schema_{table_name}.md"
                        st.session_state.csv_only_tables.add(table_name)
                        
                        imported_tables.append((uploaded_file.name, table_name))
                    except Exception as e:
                        failed_files.append((uploaded_file.name, str(e)))
                    progress_bar.progress((idx + 1) / len(uploaded_csv_files))
                
                # Rebuild KB after batch
                from rag_sql.knowledge_base import build_vectorstore
                build_vectorstore()
                
                status_text.empty()
                progress_bar.empty()

            # Scan local directory
            if directory_path:
                dir_path = Path(directory_path)
                if not dir_path.exists() or not dir_path.is_dir():
                    st.error(f"Invalid directory path: {directory_path}")
                else:
                    # Find all CSV files
                    if include_subdirs:
                        csv_files = list(dir_path.rglob("*.csv"))
                    else:
                        csv_files = list(dir_path.glob("*.csv"))
                    
                    if not csv_files and not uploaded_csv_files:
                        st.warning(f"No CSV files found in {directory_path}")
                    elif csv_files:
                        st.info(f"Found {len(csv_files)} CSV file(s) in directory. Importing...")
                        
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for idx, csv_file in enumerate(csv_files):
                            try:
                                status_text.text(f"Importing {csv_file.name}...")
                                p_df = pd.read_csv(csv_file)
                                table_name = ingest_uploaded_csv_dynamic(p_df, csv_file.name, index_rows=True)
                                st.session_state.uploaded_tables[table_name] = f"docs/schema_{table_name}.md"
                                st.session_state.csv_only_tables.add(table_name)
                                imported_tables.append((csv_file.name, table_name))
                            except Exception as e:
                                failed_files.append((csv_file.name, str(e)))
                            progress_bar.progress((idx + 1) / len(csv_files))
                        
                        # Rebuild KB after batch
                        from rag_sql.knowledge_base import build_vectorstore
                        build_vectorstore()
                        
                        status_text.empty()
                        progress_bar.empty()
            
            if imported_tables:
                st.success(f"✅ Successfully imported {len(imported_tables)} table(s)!")
                st.dataframe(pd.DataFrame(imported_tables, columns=["File", "Table Name"]))
            if failed_files:
                st.error(f"❌ Failed to import {len(failed_files)} file(s):")
                for f, e in failed_files:
                    st.write(f"- **{f}**: {e}")

    elif upload_mode == "SQL File (.sql)":
        st.subheader("📜 Execute SQL Script File")
        uploaded_sql = st.file_uploader("Upload SQL File", type=["sql"], accept_multiple_files=False)
        
        if uploaded_sql is not None:
            script = uploaded_sql.read().decode("utf-8")
            st.code(script[:1000] + ("..." if len(script) > 1000 else ""), language="sql")
            
            if st.button("🚀 Execute SQL File"):
                from rag_sql.sql_utils import execute_sql_script, get_all_tables
                try:
                    old_tables = set(get_all_tables())
                    execute_sql_script(script)
                    new_tables = set(get_all_tables()) - old_tables
                    st.success("SQL script executed successfully!")
                    if new_tables:
                        st.info(f"New tables discovered: {', '.join(new_tables)}")
                        from rag_sql.data_ingestion import write_schema_markdown
                        from rag_sql.sql_utils import DEFAULT_DB_PATH
                        import sqlite3
                        conn = sqlite3.connect(str(DEFAULT_DB_PATH))
                        try:
                            for t in new_tables:
                                df_sample = pd.read_sql_query(f"SELECT * FROM {t} LIMIT 10", conn)
                                write_schema_markdown(df_sample, t)
                                st.session_state.uploaded_tables[t] = f"docs/schema_{t}.md"
                        finally:
                            conn.close()
                    st.rerun()
                except Exception as e:
                    st.error(f"SQL Execution Error: {e}")

    elif upload_mode == "Direct SQL Entry":
        st.subheader("⌨️ Direct SQL Execution")
        sql_input = st.text_area("Enter SQL Script", height=300, placeholder="CREATE TABLE my_table (...);", help="You can run multiple statements here.")
        
        if st.button("⚡ Run SQL"):
            if sql_input.strip():
                from rag_sql.sql_utils import execute_sql_script, get_all_tables
                try:
                    old_tables = set(get_all_tables())
                    execute_sql_script(sql_input)
                    new_tables = set(get_all_tables()) - old_tables
                    st.success("SQL executed successfully!")
                    if new_tables:
                        st.info(f"New tables discovered: {', '.join(new_tables)}")
                        from rag_sql.data_ingestion import write_schema_markdown
                        from rag_sql.sql_utils import DEFAULT_DB_PATH
                        import sqlite3
                        conn = sqlite3.connect(str(DEFAULT_DB_PATH))
                        try:
                            for t in new_tables:
                                df_sample = pd.read_sql_query(f"SELECT * FROM {t} LIMIT 10", conn)
                                write_schema_markdown(df_sample, t)
                                st.session_state.uploaded_tables[t] = f"docs/schema_{t}.md"
                        finally:
                            conn.close()
                    st.rerun()
                except Exception as e:
                    st.error(f"SQL Error: {e}")

    st.markdown("---")
    st.header("📚 Upload Knowledge Base Documents")
    uploaded_kb_files = st.file_uploader("Upload PDF, TXT, Audio, or Video files for RAG", type=["pdf", "txt", "mp3", "wav", "m4a", "mp4", "mov"], accept_multiple_files=True)

    if uploaded_kb_files:
        saved_files = []
        for uploaded_file in uploaded_kb_files:
            if uploaded_file.size > 400 * 1024 * 1024:
                st.error(f"File {uploaded_file.name} is too large. Skipped.")
                continue
            file_path = UPLOAD_DIR / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            saved_files.append(uploaded_file.name)

            ext = file_path.suffix.lower()
            if ext in [".mp3", ".wav", ".m4a", ".mp4", ".mov"]:
                from rag_sql.media_transcriber import transcribe_media
                with st.spinner(f"Transcribing {uploaded_file.name}..."):
                    try:
                        transcript = transcribe_media(file_path)
                        transcript_path = file_path.with_suffix(".txt")
                        transcript_path.write_text(f"Transcript for {uploaded_file.name}:\n\n{transcript}", encoding="utf-8")
                        saved_files.append(transcript_path.name)
                    except Exception as e:
                        st.error(f"Transcription failed for {uploaded_file.name}: {e}")
        if saved_files:
            st.success(f"Saved {len(saved_files)} files. Rebuild KB Index in sidebar to include them.")
