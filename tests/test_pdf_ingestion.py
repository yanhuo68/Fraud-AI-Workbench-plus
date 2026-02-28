import pytest
from pathlib import Path
from rag_sql.build_kb_index import build_vectorstore
from reportlab.pdfgen import canvas

def create_dummy_pdf(path: Path, content: str):
    c = canvas.Canvas(str(path))
    c.drawString(100, 750, content)
    c.save()

def test_pdf_ingestion(tmp_path):
    # Setup temporary docs and output directories
    docs_dir = tmp_path / "docs"
    out_dir = tmp_path / "kb"
    docs_dir.mkdir()
    
    # Create a dummy PDF
    pdf_path = docs_dir / "test.pdf"
    unique_content = "This is a unique secret code: XYZ-999-PDF-TEST"
    create_dummy_pdf(pdf_path, unique_content)
    
    # Build index
    vs = build_vectorstore(docs_dir=docs_dir, out_dir=out_dir)
    
    # Query index
    results = vs.similarity_search("What is the secret code?", k=5)
    
    assert len(results) > 0
    
    # Check if any result contains the content (ERD might be top result if generated)
    found = any(unique_content in r.page_content for r in results)
    assert found, "Secret code not found in search results"
