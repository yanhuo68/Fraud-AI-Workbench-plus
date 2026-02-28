import streamlit as st
import pandas as pd
import sqlite3
from rag_sql.erd_generator import build_mermaid_erd, build_png_erd
from rag_sql.sql_utils import DEFAULT_DB_PATH
from rag_sql.pkfk_detector import detect_primary_key, detect_foreign_keys

def render_erd_tab():
    st.header("📊 ERD Diagram (Auto-Generated)")

    if "table_dataframes" not in st.session_state or not st.session_state.table_dataframes:
        st.info("No tables available. Upload CSV files in the Upload tab.")
        return

    all_known_tables = list(st.session_state.uploaded_tables.keys())
    selected_tables_list = st.multiselect("Select tables to include", all_known_tables, default=all_known_tables)

    if not selected_tables_list:
        st.warning("Please select at least one table.")
        return

    subset_dfs = {}
    conn = sqlite3.connect(str(DEFAULT_DB_PATH))
    try:
        for t in selected_tables_list:
            if t in st.session_state.table_dataframes:
                subset_dfs[t] = st.session_state.table_dataframes[t]
            else:
                try:
                    subset_dfs[t] = pd.read_sql_query(f"SELECT * FROM {t} LIMIT 100", conn)
                except:
                    pass
    finally:
        conn.close()

    subset_pks = {t: detect_primary_key(df) for t, df in subset_dfs.items()}
    subset_fks = detect_foreign_keys(subset_dfs, subset_pks)
    pkfk_map = {t: {"primary_key": subset_pks.get(t), "foreign_keys": [fk for fk in subset_fks if fk[0] == t]} for t in subset_dfs}

    st.subheader("Display Options")
    max_columns = st.slider("Max columns per table", 3, 50, 10, key="erd_max_cols")
    
    limited_tables = {}
    for table_name, df in subset_dfs.items():
        cols_to_keep = list(df.columns[:max_columns])
        pk = pkfk_map.get(table_name, {}).get("primary_key")
        if pk and pk not in cols_to_keep:
            cols_to_keep[-1] = pk
        limited_tables[table_name] = df[cols_to_keep]

    mermaid_text = build_mermaid_erd(limited_tables, pkfk_map)
    with st.expander("📋 View Mermaid Diagram", expanded=True):
        st.markdown(f"```mermaid\n{mermaid_text}\n```")

    if st.button("🖼️ Generate PNG ERD"):
        with st.spinner("Generating PNG..."):
            png_path = build_png_erd(limited_tables, pkfk_map)
            st.image(png_path)
            with open(png_path, "rb") as f:
                st.download_button("⬇️ Download PNG", f, "erd_diagram.png", "image/png")
