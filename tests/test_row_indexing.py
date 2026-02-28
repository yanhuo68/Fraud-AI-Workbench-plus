import pytest
import pandas as pd
from rag_sql.data_ingestion import ingest_uploaded_csv_dynamic
from pathlib import Path
import json

def test_row_indexing(tmp_path, monkeypatch):
    # Mock DOCS_DIR and DEFAULT_DB_PATH
    docs_dir = tmp_path / "docs"
    db_path = tmp_path / "data" / "test.db"
    
    # We need to monkeypatch the module-level variables in data_ingestion
    import rag_sql.data_ingestion as di
    monkeypatch.setattr(di, "DOCS_DIR", docs_dir)
    monkeypatch.setattr(di, "DEFAULT_DB_PATH", db_path)
    
    # Create dummy dataframe
    df = pd.DataFrame({
        "id": [1, 2],
        "amount": [100.50, 200.00],
        "type": ["PAYMENT", "TRANSFER"]
    })
    
    # Run ingestion with index_rows=True
    table_name = ingest_uploaded_csv_dynamic(df, "test_transactions.csv", index_rows=True)
    
    # Verify file creation
    expected_file = docs_dir / f"data_rows_{table_name}.txt"
    assert expected_file.exists()
    
    content = expected_file.read_text()
    assert "Data rows for table: test_transactions" in content
    assert "Row 0:" in content
    assert '"amount": 100.5' in content
    assert '"type": "PAYMENT"' in content
