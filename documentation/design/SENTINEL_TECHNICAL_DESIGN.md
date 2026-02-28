# 🏗️ Sentinel Fraud AI: Technical Design Documentation

This document outlines the technical architecture, design patterns, and implementation details for the core modules of the Sentinel Fraud AI Workbench.

---

## 📂 System Overview
Sentinel is built on a **Modular Streamlit Framework**. The application logic is decoupled into specific tab controllers located in `src/app/tabs/`, while core business logic (ML, RAG, Agents) resides in dedicated backend packages.

---

## 1. Data Ingestion & Multi-Modal Sync
**File**: `src/app/tabs/upload_tab.py`

### Description
Handles the acquisition and normalization of structured (CSV, SQL) and unstructured (PDF, TXT, Media) data. It centralizes the "operational baseline" by synchronizing file uploads with a local SQLite database and a FAISS vector store.

### Design & Workflow
1.  **Multi-Channel Upload**: Supports local file selection, directory scanning, and direct SQL input.
2.  **Dynamic Ingestion**:
    *   **CSV**: Uses `pandas` for cleaning and `sqlalchemy` to mirror the data into SQLite.
    *   **Media**: Routes audio/video to `pydub` and `openai-whisper` for transcription.
    *   **KB Docs**: Chunks text using `RecursiveCharacterTextSplitter` from LangChain.
3.  **State Management**: Registers new tables in `st.session_state.uploaded_tables` to trigger UI updates across other tabs.

### ⚠️ Precautions
*   **Memory Overhead**: Large CSVs (>400MB) are blocked to prevent container crashes.
*   **Schema Collisions**: Avoid uploading CSVs with spaces or special characters in filenames, as they serve as SQL table names.

### 📚 Libraries
`pandas`, `sqlite3`, `pydub`, `langchain`, `shutil`, `sqlalchemy`

---

## 2. Anomaly Detection Engine
**File**: `src/app/tabs/ml_dashboard.py`

### Design & Workflow
1.  **Unified Input Selection**: Implements a `Combined Dataset Selector` that aggregates direct CSV `DataFrame` uploads and SQLite `Table` references.
2.  **CSV-Only Filtering**: Logic filters database tables via `st.session_state.csv_only_tables` to exclude non-analytical system or metadata tables.
3.  **Interactive Target Mapping**: Provides a manual `target_col` selection UI with real-time fraud presence metrics (rate/count).
4.  **Feature Vectorization**: User selects numeric features which are filled and normalized.
5.  **Model Execution**: Runs Scikit-learn's `IsolationForest` or `RandomForestClassifier`.
6.  **Dimensionality Reduction & Visualization**: Implements **PCA** to project high-dimensional data into 2D Plotly scatter plots.
7.  **State Integrity**: Implements auto-reset triggers that purge `ml_results` and `model_comp_results` upon dataset context switches.

### ⚠️ Precautions
*   **Feature Scaling**: The current implementation fill NaNs with 0. Ensure datasets are reasonably cleaned before deployment.
*   **Class Imbalance**: For supervised Random Forest, ensure at least a few positive (fraud) cases exist in the target column.

### 📚 Libraries
`scikit-learn`, `numpy`, `plotly`, `pandas`

---

## 3. Model Comparison Warroom
**Logic**: `src/ml/compare_models.py`

### Description
A comparative benchmarking suite that evaluates multiple machine learning architectures against ground-truth fraud labels.

### Design & Workflow
1.  **Parallel Execution**: Simultaneously evaluates 7 architectures: Random Forest, Gradient Boosting, Logistic Regression, Isolation Forest, LOF, One-Class SVM, and Gradient Boosting.
2.  **Dataset Context**: Leverages the unified selector to benchmark traditional CSV files against database-resident tables.
3.  **Metric Aggregation**: Computes a unified matrix of Precision, Recall, F1, and AUC.
4.  **LLM Synthesizer**: Metric matrices are interpreted by a "Router LLM" to provide strategic deployment recommendations.

### ⚠️ Precautions
*   **Compute Intensive**: Running 6 models on millions of rows can be slow. Sentinel implements automatic data sampling for datasets exceeding 100k rows.

### 📚 Libraries
`xgboost`, `lightgbm`, `scikit-learn`, `langchain`

---

## 4. SQL RAG Assistant
**File**: `src/app/tabs/sql_rag_tab.py`

### Description
An NL-to-SQL interface that bridges structured data querying with document-based policy grounding.

### Design & Workflow
1.  **Schema Context Injection**: Extracts metadata and schema descriptions from `docs/` and passes them to the LLM.
2.  **NL-to-SQL Synthesis**: LLM generates a SQLite query based on user intent.
3.  **Grounding**: SQL results are combined with retrieved documents from the Knowledge Base (FAISS).
4.  **Reasoning**: A final LLM pass synthesizes the data results and policy context into a comprehensive "Insight".

### ⚠️ Precautions
*   **Hallucination**: Always verify the generated SQL code in the `st.code` block before trusting the result.
*   **Table References**: Ensure the correct table is selected in the dropdown to provide the LLM with the right schema context.

### 📚 Libraries
`langchain`, `faiss-cpu`, `sqlite3`, `re`

---

## 5. Knowledge-Base (KB) Chat
**File**: `src/app/tabs/kb_chat_tab.py`

### Description
A specialized RAG interface for direct conversation with compliance and fraud policy documents.

### Design & Workflow
1.  **Vector Retrieval**: Semantic search using `FAISS` with varying similarity scores.
2.  **RAG Inspector**: A custom layout that shows the retrieved "Source Segments" alongside the answer.
3.  **Comparison Mode**: Runs a "Controlled Experiment" (Standard LLM vs RAG) to demonstrate the value of the Knowledge Base.

### ⚠️ Precautions
*   **Index Freshness**: If new documents are uploaded, the "Rebuild KB Index" button in the sidebar *must* be clicked to refresh the vector store.

### 📚 Libraries
`faiss-cpu`, `langchain-community`, `sentence-transformers` (if local)

---

## 6. Multi-Agent Fraud Investigation
**File**: `src/app/tabs/agents_tab.py` & `src/agents/fraud_agent.py`

### Description
The "Brain" of the platform. A multi-agent system built on **LangGraph** that autonomously traverses data and policies.

### Design & Workflow
1.  **ReAct Pattern**: Agents use tools (SQL, KB Search) in a loop until a verdict is reached.
2.  **State Machine**: Implemented via LangGraph to manage "Memory" and "Checkpoints".
3.  **Execution Replay**: Custom logic captures every "node transition" and renders it in the **Execution Player**, allowing investigators to audit the AI's decision path.

### ⚠️ Precautions
*   **Recursion Limits**: Complex investigations are capped at 20 steps to prevent infinite loops and API cost spikes.

### 📚 Libraries
`langgraph`, `langchain`, `pydantic`

---

## 7. Workflow & ERD Visualizers
**Files**: `src/app/tabs/workflows_tab.py` | `src/app/tabs/erd_tab.py`

### Description
Utility modules for technical auditing and database understanding.

### Design & Workflow
1.  **Mermaid Translation**:
    *   **Workflows**: Translates LangGraph objects into Mermaid.js notation.
    *   **ERD**: Analyzes DataFrame samples and detects PK/FK matches using a custom `pkfk_detector.py`.
2.  **Static Rendering**: Uses Mermaid-to-PNG converters (or standard Mermaid markdown) for high-impact visual representation.

### ⚠️ Precautions
*   **Diagram Complexity**: Large databases can create "Spaghetti ERDs". Sentinel uses a "Selective Table" filter and "Column Limit" slider to mitigate this.

### 📚 Libraries
`graphviz`, `mermaid-js` (markdown rendering), `matplotlib` (for PNG fallback), `networkx`
