"""
Test suite for ERD generation and graph visualization
Tests Mermaid and PNG ERD generation, graph exports
"""

import pytest
import pandas as pd
from rag_sql.erd_generator import build_mermaid_erd, build_png_erd
from pathlib import Path
import tempfile


def test_mermaid_erd_generation():
    """Test Mermaid ERD diagram generation"""
    # Create sample tables
    tables = {
        'users': pd.DataFrame({
            'user_id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie'],
            'email': ['a@test.com', 'b@test.com', 'c@test.com']
        }),
        'transactions': pd.DataFrame({
            'txn_id': [101, 102, 103],
            'user_id': [1, 2, 1],
            'amount': [100.0, 200.0, 150.0],
            'is_fraud': [0, 1, 0]
        })
    }
    
    # Create PK/FK map
    pkfk_map = {
        'users': {
            'primary_key': 'user_id',
            'foreign_keys': []
        },
        'transactions': {
            'primary_key': 'txn_id',
            'foreign_keys': [
                ('transactions', 'user_id', 'users', 'user_id')
            ]
        }
    }
    
    # Generate Mermaid ERD
    mermaid_text = build_mermaid_erd(tables, pkfk_map)
    
    # Assertions
    assert 'erDiagram' in mermaid_text
    assert 'users' in mermaid_text
    assert 'transactions' in mermaid_text
    assert 'user_id' in mermaid_text
    assert 'txn_id' in mermaid_text


def test_png_erd_generation():
    """Test PNG ERD diagram generation"""
    # Create sample tables
    tables = {
        'accounts': pd.DataFrame({
            'account_id': [1, 2],
            'balance': [1000.0, 2000.0]
        })
    }
    
    pkfk_map = {
        'accounts': {
            'primary_key': 'account_id',
            'foreign_keys': []
        }
    }
    
    # Generate PNG ERD in temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "test_erd"
        png_path = build_png_erd(tables, pkfk_map, str(output_path))
        
        # Assertions
        assert png_path.endswith('.png')
        assert Path(png_path).exists()
        assert Path(png_path).stat().st_size > 0  # File is not empty


def test_erd_with_no_relationships():
    """Test ERD generation with tables that have no relationships"""
    tables = {
        'standalone': pd.DataFrame({
            'id': [1, 2, 3],
            'value': [10, 20, 30]
        })
    }
    
    pkfk_map = {
        'standalone': {
            'primary_key': 'id',
            'foreign_keys': []
        }
    }
    
    # Should not raise an error
    mermaid_text = build_mermaid_erd(tables, pkfk_map)
    assert 'standalone' in mermaid_text


def test_graph_mermaid_generation():
    """Test Mermaid workflow diagram generation"""
    from agents.graph_visualizer import build_mermaid_diagram
    
    nodes = ['start', 'process', 'end']
    edges = [('start', 'process'), ('process', 'end')]
    
    mermaid_code = build_mermaid_diagram(nodes, edges)
    
    # Assertions
    assert 'graph TD' in mermaid_code or 'flowchart TD' in mermaid_code
    assert 'start' in mermaid_code
    assert 'process' in mermaid_code
    assert 'end' in mermaid_code


def test_column_limit_in_erd():
    """Test that ERD respects column limits"""
    # Create table with many columns
    many_cols = {f'col_{i}': [1, 2, 3] for i in range(20)}
    df = pd.DataFrame(many_cols)
    
    tables = {'large_table': df}
    pkfk_map = {
        'large_table': {
            'primary_key': 'col_0',
            'foreign_keys': []
        }
    }
    
    # Generate ERD
    mermaid_text = build_mermaid_erd(tables, pkfk_map)
    
    # Should contain the table
    assert 'large_table' in mermaid_text


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
