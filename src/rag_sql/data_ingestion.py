# rag_sql/data_ingestion.py

from pathlib import Path
import pandas as pd
import sqlite3
from datetime import datetime
import re
from typing import List
import streamlit as st
from rag_sql.pkfk_detector import detect_primary_key, detect_foreign_keys

import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "data/db/rag1.db"))
DOCS_DIR = Path(os.getenv("DOCS_DIR", "docs"))


def sanitize_table_name(filename: str) -> str:
    """
    Convert filename to a safe SQLite table name.
    Examples:
        "Fraud Data.csv" -> "fraud_data"
        "2024-Jan-Transactions.csv" -> "t2024_jan_transactions"
    """
    name = filename.lower()
    name = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
    if name[0].isdigit():
        name = "t_" + name
    return name


def write_schema_markdown(df: pd.DataFrame, table_name: str):
    schema_path = DOCS_DIR / f"schema_{table_name}.md"
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append(f"# Schema for `{table_name}`\n")
    lines.append(f"_Generated: {datetime.utcnow().isoformat(timespec='seconds')}Z_\n\n")
    lines.append("| Column | Pandas Type | SQL Type | Null Count | Sample |\n")
    lines.append("|--------|-------------|----------|------------|--------|\n")

    for col in df.columns:
        dtype = str(df[col].dtype)

        if "int" in dtype:
            sql_type = "INTEGER"
        elif "float" in dtype:
            sql_type = "REAL"
        else:
            sql_type = "TEXT"

        nulls = df[col].isna().sum()
        sample = str(df[col].dropna().iloc[0]) if df[col].dropna().any() else ""

        lines.append(f"| {col} | {dtype} | {sql_type} | {nulls} | {sample} |\n")

    lines.append("\n")
    lines.append("### Notes\n")
    lines.append(f"- Table name: `{table_name}`\n")
    lines.append("- Generated automatically from uploaded CSV.\n")

    schema_path.write_text("".join(lines), encoding="utf-8")
    return schema_path

def write_schema_markdown_with_pkfk(
    df: pd.DataFrame,
    table_name: str,
    primary_key: str | None,
    foreign_keys: List[tuple],
):
    schema_path = DOCS_DIR / f"schema_{table_name}.md"
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append(f"# Schema for `{table_name}`\n")
    lines.append(f"_Generated: {datetime.utcnow().isoformat(timespec='seconds')}Z_\n\n")

    # Primary Key
    lines.append("## Primary Key\n")
    lines.append(f"- `{primary_key}`\n\n" if primary_key else "- None detected\n\n")

    # Foreign Keys
    lines.append("## Foreign Keys\n")
    if foreign_keys:
        for fk in foreign_keys:
            table_A, colA, table_B, pkB = fk
            lines.append(f"- `{colA}` → `{table_B}.{pkB}`\n")
    else:
        lines.append("- None detected\n")
    lines.append("\n")

    # Columns table
    lines.append("## Columns\n")
    lines.append("| Column | Pandas Type | Nulls | Sample |\n")
    lines.append("|--------|-------------|--------|---------|\n")
    for col in df.columns:
        dtype = str(df[col].dtype)
        nulls = df[col].isna().sum()
        sample = str(df[col].dropna().iloc[0]) if df[col].dropna().any() else ""
        lines.append(f"| {col} | {dtype} | {nulls} | {sample} |\n")

    schema_path.write_text("".join(lines), encoding="utf-8")
    return schema_path

def ingest_uploaded_csv_dynamic(df: pd.DataFrame, filename: str, index_rows: bool = False):
    from rag_sql.pkfk_detector import detect_primary_key, detect_foreign_keys
    import json

    table_name = sanitize_table_name(filename)

    # Save table
    if not DEFAULT_DB_PATH.parent.exists():
        DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        
    conn = sqlite3.connect(str(DEFAULT_DB_PATH))
    try:
        df.to_sql(table_name, conn, if_exists="replace", index=False, chunksize=10000)
    finally:
        conn.close()

    # Detect PK
    pk = detect_primary_key(df)

    # Store for FK detection later
    if "table_dataframes" not in st.session_state:
        st.session_state.table_dataframes = {}
    st.session_state.table_dataframes[table_name] = df

    # Detect FK across all tables
    primary_keys = {t: detect_primary_key(df_t) for t, df_t in st.session_state.table_dataframes.items()}
    foreign_keys = detect_foreign_keys(st.session_state.table_dataframes, primary_keys)

    # Store PK/FK mapping
    if "table_pkfk" not in st.session_state:
        st.session_state.table_pkfk = {}
    st.session_state.table_pkfk[table_name] = {
        "primary_key": pk,
        "foreign_keys": [fk for fk in foreign_keys if fk[0] == table_name]
    }

    # Write schema file including PK/FK
    schema_path = write_schema_markdown_with_pkfk(df, table_name, pk, st.session_state.table_pkfk[table_name]["foreign_keys"])

    # Optional: Index rows as text documents
    if index_rows:
        row_doc_path = DOCS_DIR / f"data_rows_{table_name}.txt"
        DOCS_DIR.mkdir(parents=True, exist_ok=True)
        
        lines = []
        lines.append(f"Data rows for table: {table_name}\n")
        # Limit to first 1000 rows to prevent explosion if user checks it for massive file
        # or maybe we just warn the user. Let's limit for safety in this MVP.
        limit = 2000
        count = 0
        for i, row in df.iterrows():
            if count >= limit:
                lines.append(f"... (truncated after {limit} rows) ...\n")
                break
            # Convert row to JSON string for structured context
            row_str = json.dumps(row.to_dict(), default=str)
            lines.append(f"Row {i}: {row_str}\n")
            count += 1
            
        row_doc_path.write_text("".join(lines), encoding="utf-8")
        st.toast(f"Saved {count} rows to {row_doc_path.name} for indexing.")

    return table_name
