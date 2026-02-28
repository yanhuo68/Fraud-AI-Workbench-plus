from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def create_manual():
    doc = Document()

    # --- Header ---
    section = doc.sections[0]
    header = section.header
    header_para = header.paragraphs[0]
    header_para.text = "Sentinel Fraud AI Workbench - Product Manual"
    header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # --- Cover Page ---
    # Add space before
    for _ in range(10):
        doc.add_paragraph()
    
    title = doc.add_heading("🛡️ SENTINEL FRAUD AI", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph("Comprehensive Workbench for Financial Intelligence")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    version = doc.add_paragraph("Version 1.2.0 | February 2026")
    version.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()

    # --- TOC Placeholder ---
    doc.add_heading("Table of Contents", level=1)
    doc.add_paragraph("[Table of Contents - Automatically generated in Word]")
    doc.add_page_break()

    # --- Introduction ---
    doc.add_heading("1. Introduction", level=1)
    doc.add_paragraph(
        "Sentinel is an enterprise-grade fraud detection and analysis ecosystem. "
        "It synthesizes High-Fidelity Machine Learning, Autonomous ReAct Agents, "
        "and Vector-Grounding (RAG) into a unified command-center for financial intelligence."
    )
    doc.add_paragraph(
        "Key capabilities include modular architecture, professional UI/UX, cognitive agent intelligence, "
        "and multi-modal data ingestion including audio/video transcription."
    )

    # --- Feature Tabs ---
    tabs = [
        {
            "name": "📁 Upload Data",
            "intro": "The operational baseline for all investigations. Supports CSV, SQL scripts, and Knowledge Base artifacts.",
            "workflow": "1. Ingest flat CSVs or standard SQL scripts. 2. Build Vector Store for RAG components. 3. Auto-transcribe media files."
        },
        {
            "name": "📈 ML Dashboard",
            "intro": "Unsupervised outlier detection using Isolation Forest and Interactive PCA mapping.",
            "workflow": "1. Select target features. 2. Configure contamination levels. 3. Visualize anomalies on the Plotly map."
        },
        {
            "name": "📊 Model Comparison",
            "intro": "Side-by-side warroom for benchmarking 6 distinct ML architectures (XGBoost, etc.).",
            "workflow": "1. Run all models across the dataset. 2. Analyze Precision, Recall, and ROC curves. 3. Get AI performance insights."
        },
        {
            "name": "🧠 SQL RAG Assistant",
            "intro": "Natural Language to SQL synthesis grounded in institutional Knowledge Bases.",
            "workflow": "1. Ask text-based questions. 2. Review generated SQL logic. 3. Inspect RAG context sources."
        },
        {
            "name": "📚 KB Chat",
            "intro": "Dedicated portal for exploring internal fraud documentation and compliance policies.",
            "workflow": "1. Direct Q&A with indexed PDF/Text files. 2. Inspect grounding sources. 3. Compare RAG vs Non-RAG modes."
        },
        {
            "name": "🤖 Agents",
            "intro": "Autonomous multi-step deep-dives powered by LangGraph ReAct logic.",
            "workflow": "1. Provide high-level investigative queries. 2. Watch agent select tools (SQL/KB). 3. Replay logic via Execution Player."
        },
        {
            "name": "🗺️ Workflows",
            "intro": "Visualize the 'brains' of the platform underlying agentic graphs.",
            "workflow": "1. Inspect logic nodes and transitions. 2. Export diagrams as Mermaid or PNG. 3. Audit architectural flow."
        },
        {
            "name": "🤖 ERD Diagram",
            "intro": "Automatically map complex relationships between financial data tables.",
            "workflow": "1. Auto-detect PK/FK relationships. 2. Adjust column display depth. 3. Export high-res Mermaid diagrams."
        }
    ]

    for i, tab in enumerate(tabs, 2):
        doc.add_heading(f"{i}. Tab: {tab['name']}", level=1)
        
        doc.add_heading("Introduction", level=2)
        doc.add_paragraph(tab['intro'])
        
        doc.add_heading("Workflow", level=2)
        doc.add_paragraph(tab['workflow'])
        
        doc.add_heading("Screen", level=2)
        doc.add_paragraph("[Screen Image Placeholder]")
        doc.add_paragraph() # Spacer

    # --- Footer ---
    footer = section.footer
    f_para = footer.paragraphs[0]
    f_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # Add page number logic (OxML)
    add_page_number(f_para)

    # Save
    path = "SENTINEL_PRODUCT_MANUAL.docx"
    doc.save(path)
    print(f"Manual saved to {path}")

def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    page_run = paragraph.add_run()
    t1 = OxmlElement('w:t')
    t1.set(qn('xml:space'), 'preserve')
    t1.text = 'Page '
    page_run._r.append(t1)

    page_num_run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    page_num_run._r.append(fldChar1)
    page_num_run._r.append(instrText)
    page_num_run._r.append(fldChar2)

    of_run = paragraph.add_run()
    t2 = OxmlElement('w:t')
    t2.set(qn('xml:space'), 'preserve')
    t2.text = ' of '
    of_run._r.append(t2)

    num_pages_run = paragraph.add_run()
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'begin')
    instrText2 = OxmlElement('w:instrText')
    instrText2.set(qn('xml:space'), 'preserve')
    instrText2.text = "NUMPAGES"
    fldChar4 = OxmlElement('w:fldChar')
    fldChar4.set(qn('w:fldCharType'), 'end')
    num_pages_run._r.append(fldChar3)
    num_pages_run._r.append(instrText2)
    num_pages_run._r.append(fldChar4)

if __name__ == "__main__":
    create_manual()
