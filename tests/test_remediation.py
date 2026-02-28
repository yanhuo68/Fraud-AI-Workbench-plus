import unittest
import pandas as pd
import sqlite3
import os
from pathlib import Path
from rag_sql.sql_validator import validate_sql_query
from rag_sql.data_ingestion import ingest_uploaded_csv_dynamic
from rag_sql.sql_utils import run_sql_query
import streamlit as st

# Mock session state
if not hasattr(st, "session_state"):
    st.session_state = {}

class TestRemediation(unittest.TestCase):

    def test_sql_validator(self):
        # Valid queries
        self.assertTrue(validate_sql_query("SELECT * FROM table"))
        self.assertTrue(validate_sql_query("WITH cte AS (SELECT 1) SELECT * FROM cte"))
        self.assertTrue(validate_sql_query("SELECT count(*) FROM table WHERE id = 1"))

        # Invalid queries
        self.assertFalse(validate_sql_query("DROP TABLE table"))
        self.assertFalse(validate_sql_query("DELETE FROM table"))
        self.assertFalse(validate_sql_query("INSERT INTO table VALUES (1)"))
        self.assertFalse(validate_sql_query("UPDATE table SET id = 2"))
        self.assertFalse(validate_sql_query("SELECT * FROM table; DROP TABLE table"))
        self.assertFalse(validate_sql_query("/* comment */ DROP TABLE table"))

    def test_chunked_ingestion(self):
        # Create a dummy CSV
        csv_path = "test_chunked.csv"
        df = pd.DataFrame({'a': range(100), 'b': range(100)})
        df.to_csv(csv_path, index=False)

        # Ingest
        try:
            table_name = ingest_uploaded_csv_dynamic(df, csv_path)
            
            # Verify data in SQLite
            db_path = Path(os.getenv("DB_PATH", "data/db/rag1.db"))
            conn = sqlite3.connect(str(db_path))
            df_read = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            conn.close()
            
            self.assertEqual(len(df_read), 100)
        finally:
            if os.path.exists(csv_path):
                os.remove(csv_path)

if __name__ == '__main__':
    unittest.main()
