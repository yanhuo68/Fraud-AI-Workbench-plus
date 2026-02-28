# rag_sql/sql_utils.py

"""
Utilities for executing SQL against the SQLite database used by SQL RAG.
"""

from pathlib import Path
from typing import Tuple, List, Any

import sqlite3
import pandas as pd

import os
from dotenv import load_dotenv
from rag_sql.sql_validator import validate_sql_query

load_dotenv()

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "data/db/rag1.db"))


def run_sql_query(
    query: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> Tuple[pd.DataFrame, List[str]]:
    """
    Execute a SQL query and return:
    - DataFrame of results
    - List of column names

    Raises sqlite3.Error if SQL is invalid.
    """
    if not validate_sql_query(query):
        raise ValueError("SQL Query validation failed: Only SELECT statements are allowed.")

    conn = sqlite3.connect(str(db_path))
    try:
        df = pd.read_sql_query(query, conn)
    finally:
        conn.close()

    cols = list(df.columns)
    return df, cols


def get_all_tables(db_path: Path = DEFAULT_DB_PATH) -> List[str]:
    """
    List all tables in the database except internal SQLite tables.
    """
    if not db_path.exists():
        return []
        
    conn = sqlite3.connect(str(db_path))
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in cursor.fetchall()]
        return tables
    finally:
        conn.close()

def execute_sql_script(
    script: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> None:
    """
    Execute a multi-statement SQL script (DDL/DML).
    No results are returned as scripts typically contain non-SELECT statements.
    """
    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(script)
        conn.commit()
    finally:
        conn.close()
