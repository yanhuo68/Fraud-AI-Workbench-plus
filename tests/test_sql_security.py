import pytest
from rag_sql.sql_validator import validate_sql_query

def test_valid_select():
    assert validate_sql_query("SELECT * FROM transactions") is True
    assert validate_sql_query("SELECT count(*) FROM users WHERE id = 1") is True
    assert validate_sql_query("WITH cte AS (SELECT * FROM t) SELECT * FROM cte") is True

def test_block_drop():
    assert validate_sql_query("DROP TABLE transactions") is False
    assert validate_sql_query("SELECT * FROM t; DROP TABLE t") is False

def test_block_delete():
    assert validate_sql_query("DELETE FROM transactions") is False

def test_block_update():
    assert validate_sql_query("UPDATE transactions SET amount = 0") is False

def test_block_insert():
    assert validate_sql_query("INSERT INTO transactions VALUES (1)") is False

def test_block_alter():
    assert validate_sql_query("ALTER TABLE transactions ADD COLUMN hacked int") is False

def test_case_insensitivity():
    assert validate_sql_query("select * from t") is True
    assert validate_sql_query("drop table t") is False
