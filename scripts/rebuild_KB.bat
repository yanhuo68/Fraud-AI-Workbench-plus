# from project root
export PYTHONPATH=src
python -m rag_sql.build_kb_index

# or explicitly
python rag_sql/build_kb_index.py --docs-dir docs --out-dir data/kb
