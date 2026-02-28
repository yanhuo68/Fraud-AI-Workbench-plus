# 🛡️ Sentinel Fraud AI Workbench: User Manual

Welcome to the official user manual for **Sentinel**, a high-fidelity intelligence platform designed for modern financial fraud detection and investigation.

---

## 📋 Table of Contents
1. [Data Ingestion & Management](#1-data-ingestion--management)
2. [Anomaly Detection Dashboard](#2-anomaly-detection-dashboard)
3. [Model Comparison Warroom](#3-model-comparison-warroom)
4. [SQL RAG Assistant](#4-sql-rag-assistant)
5. [Knowledge-Base Chat](#5-knowledge-base-chat)
6. [Multi-Agent Investigation](#6-multi-agent-investigation)
7. [Workflow & Logic Visualization](#7-workflow--logic-visualization)
8. [Entity Relationship Management](#8-entity-relationship-management)
9. [Integrated Help & Documentation](#9-integrated-help--documentation)
10. [Investigative Workflow (Step-by-Step)](#investigative-workflow-step-by-step)

---

## 1. Data Ingestion & Management
**Tab: 📁 Upload Data**

This module is the operational baseline for all investigations. It supports multi-modal data ingestion.

### Capabilities:
*   **Structured Data (CSV)**: 
    *   **Single Upload**: Import individual transaction logs.
    *   **Directory Scan**: Point Sentinel to a local path to recursively ingest all CSV files.
*   **SQL Execution**: 
    *   **Script Upload**: Execute entire `.sql` files to rebuild database states.
    *   **Direct Entry**: Run ad-hoc SQL commands to create tables or manipulate data.
*   **Knowledge Base (PDF/TXT/Media)**:
    *   Ingest policy documents, fraud rules, or investigation notes.
    *   **Auto-Transcription**: Media files (MP4, MP3, MOV) are automatically transcribed into searchable text via the Whisper engine.
*   **Vector Indexing**: Optional indexing of table rows for RAG-based search.

---

## 2. Anomaly Detection Dashboard
**Tab: 📈 ML Dashboard**

Deploy unsupervised and supervised models to identify high-risk outliers in your transaction stream.

### Capabilities:
*   **Unified Dataset Selector**: Choose between recently uploaded CSV files or pre-ingested database tables directly within the tab.
    *   *Note: Only analytical tables (CSV-originated) are displayed to reduce noise.*
*   **Target Column Designation**: Manually specify which column represents the "Fraud Flag" (Target). 
    *   **Live Metrics**: View fraud distribution (rate and count) immediately upon selecting a target.
*   **Model Selection**: Deploy **Isolation Forest** (Unsupervised) or **Random Forest** (Supervised).
*   **Feature Tuning**: Choose specific financial features for analysis.
*   **Interactive PCA Mapping**: Uses Plotly to project multi-dimensional data into a 2D map. 
*   **Smart Auto-Reset**: Switching datasets automatically clears previous results and maps to ensure data integrity.

---

## 3. Model Comparison Warroom
**Tab: 📊 Model Comparison**

The "Warroom" evaluates multiple detection strategies simultaneously.

### Capabilities:
*   **Flexible Source Selection**: Benchmark models on any uploaded CSV or database table.
*   **Custom Target Mapping**: Explicitly define the fraud indicator column for benchmarking, enabling analysis of non-standard datasets.
*   **Side-by-Side Evaluation**: Simultaneously runs:
    1. Logistic Regression
    2. Support Vector Machine (SVM)
    3. Random Forest
    4. Gradient Boosting
    5. Isolation Forest
    6. Local Outlier Factor (LOF)
    7. One-Class SVM
*   **Metrics Synthesis**: Displays Precision, Recall, F1-Score, and AUC.
*   **AI Interpretation**: Sentinel uses a Connected LLM to analyze performance and provide strategic recommendations.

---

## 4. SQL RAG Assistant
**Tab: 🧠 SQL RAG Assistant**

Bridging the gap between raw data and natural language intelligence.

### Capabilities:
*   **NL-to-SQL**: Ask "Show me the top 10 suspicious transfers above $5000" and Sentinel generates the SQLite code automatically.
*   **Contextual Guarding**: The AI reads the table schema and your uploaded "Fraud Rules" to provide a detailed explanation of the results.
*   **Sample Intelligence**: A drop-down menu of typical investigative questions for rapid triage.

---

## 5. Knowledge-Base Chat
**Tab: 📚 KB Chat**

A dedicated portal for exploring internal fraud documentation and compliance policies.

### Capabilities:
*   **Policy Q&A**: Ask complex questions about fraud indicators or legal procedures.
*   **RAG vs. No-RAG**: Switch modes to see how much more accurate the AI becomes when "grounded" in your specific knowledge base.
*   **Source Inspection**: Use the "Context Inspector" to see exactly which page or document the AI used to form its answer.

---

## 6. Multi-Agent Investigation
**Tab: 🤖 Agents**

Deploy autonomous agents to perform deep-dive investigations that would take humans hours.

### Capabilities:
*   **Autonomous Triage**: Agents can query SQL, search the Knowledge Base, and follow a chain-of-thought to reach a verdict.
*   **Execution Player**: A frame-by-frame replay system. Re-watch an agent's investigation to verify its logic.
*   **Live Tracing**: See the agent's internal dialogue and tool usage in real-time.

---

## 7. Workflow & Logic Visualization
**Tab: 🗺️ Workflows**

Audit the "brains" of the platform by visualizing the underlying agentic graphs.

### Capabilities:
*   **Logic Mapping**: See the LangGraph structure of the Fraud investigation engine.
*   **Mermaid Export**: Download the logic maps as code for use in institutional documentation.
*   **PNG Generation**: Export high-resolution diagrams for audit reports.

---

## 8. Entity Relationship Management
**Tab: 🤖 ERD Diagram**

Automatically understand the complex relationships between your financial data tables.

### Capabilities:
*   **Auto-Schema Mapping**: Detects Primary Keys (PK) and Foreign Keys (FK) relationships automatically.
*   **Dynamic Visualization**: Interactive ERD diagrams using Mermaid.
*   **Selective Zoom**: Sliders for column limits to keep diagrams readable even for massive enterprise schemas.

---

## 9. Integrated Help & Documentation
**Sidebar Section: 📚 Help & Documentation**

Sentinel features a high-fidelity documentation viewer that allows you to read technical manuals without leaving the application.

### Capabilities:
*   **Integrated Rendering**: Select any manual from the sidebar dropdown to render it directly in the main investigation area.
*   **Non-Blocking Workflow**: Toggle between tabs while help is active. The system remembers your reading position.
*   **Privacy Guides**: Access the [🔌 Local LLM Guide](../design/LOCAL_LLM_GUIDE.md) for instructions on air-gapped deployment.

---

## 🏁 Investigative Workflow (Step-by-Step)

To perform a successful investigation using the Sentinel Workbench, follow this tactical sequence:

1.  **Ingestion**: Upload your transaction CSV in the **Upload Data** tab.
2.  **Mapping**: Check the **ERD Diagram** tab to ensure the system correctly understands table relationships.
3.  **Targeting**: In the **ML Dashboard**, select your dataset and explicitly designate the **Fraud Indicator Column**. Observe the fraud rate metrics to verify selection.
4.  **Detection**: Select features and run **Isolation Forest**. Identify red dots (anomalies) on the PCA map.
5.  **Triage**: Switch to **SQL RAG Assistant**. Ask: "Which of the detected anomalies have high transaction amounts?"
6.  **Autonomous Deep-Dive**: Use the **Agents** tab for root-cause analysis on suspicious entities.

### ⚠️ Demo Data Tip:
Pre-prepared demo artifacts are available in the repository at `data/raw/`:
- **CSV**: `Fraud Detection Dataset.csv`, `creditcard-fraud-data.csv` (80k optimized)
- **SQL**: Sequential scripts `step_1` to `step_5`.
- **Media**: `PEI lighthouse at the risk.mp3/mp4` for transcription & RAG testing.

---
*Sentinel Fraud AI v1.1.0 | Documentation | Confidential*
