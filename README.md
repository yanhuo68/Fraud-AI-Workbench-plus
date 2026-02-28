# 🛡️ Sentinel Fraud AI Workbench

An enterprise-grade fraud detection and analysis ecosystem. Sentinel synthesizes **High-Fidelity Machine Learning**, **Autonomous ReAct Agents**, and **Vector-Grounding (RAG)** into a unified command-center for financial intelligence.

---

## 🌟 Key Capabilities

### 🏢 Industrial UI/UX
- **Professional Light Theme**: High-legibility, low-strain "Professional Light" aesthetic with glassmorphism sidebar.
- **Strategic Onboarding**: Card-based "Quick Start" roadmap for immediate departmental deployment.
- **Enterprise Typography**: Integrated Inter typeface for research-grade readability.

### 🤖 Cognitive Intelligence
- **Fraud Investigation Agents**: Autonomous multi-step deep-dives powered by **LangGraph**.
- **Execution Player**: Frame-by-frame visual replay of agent reasoning and tool usage.
- **Integrated Help Viewer**: State-based manual rendering directly within the investigation area.
- **SQL RAG Assistant**: Natural Language to SQL synthesis grounded in institutional Knowledge Bases.

### 📈 Predictive Surveillance
- **ML Dashboard**: Unified dataset selection from CSVs or DB tables with interactive **Plotly** PCA mapping.
- **Model Warroom**: Side-by-side benchmarking of 7+ architectures with automated target column designation and fraud rate metrics.
- **Visual Evidence**: Auto-generated ERDs and Workflow Logic Maps (Mermaid).

### 🔬 Technical Arsenal
- **Media Transcription**: Whisper-powered extraction of evidence from audio/video investigation notes.
- **Air-Gap Capability**: Full support for local LLMs (**Ollama**, **LM Studio**) for high-security environments.
- **Modular Core**: High-performance architecture decoupled into standalone feature controllers.

---

## 🚀 Deployment Guide

### Prerequisites
- Python 3.11+
- [Ollama](https://ollama.ai/) or [LM Studio](https://lmstudio.ai/) (Optional for local inference)
- [Graphviz](https://graphviz.org/download/) (For ERD generation)

### 🐋 Docker Deployment (Recommended)
Sentinel is optimized for containerized environments.

```bash
# 1. Clone & Navigate
git clone <repository-url>
cd sentinel-fraud-ai

# 2. Configure Environment
cp .env.example .env
# Add your API keys to .env

# 3. Launch
docker-compose up --build
```
Access the workbench at `http://localhost:8502`

### 🐍 Local Python Installation
1. **Prepare Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Launch Workbench**:
   ```bash
   streamlit run src/app/dashboard.py
   ```

---

## 🎁 Try with Demo Data
The repository includes a comprehensive set of demo artifacts in `data/raw/`. Follow these steps to hydrate your workbench:

1.  **📊 Load Transactions**: 
    - Go to **📁 Upload Data** tab.
    - Drag and drop `data/raw/Fraud Detection Dataset.csv` or the optimized `data/raw/creditcard-fraud-data.csv` (80k rows).
2.  **🗄️ Hydrate Relational DB**:
    - Still in **📁 Upload Data**, use the **SQL Script Upload** (or Direct SQL) section.
    - Run the `step_1` through `step_5` SQL scripts in sequence to build a multi-table commerce schema.
3.  **📚 Populate Knowledge Base**:
    - Upload `data/raw/Canada.pdf` or the **MP3/MP4** media files. 
    - Sentinel will automatically transcribe the audio and index the documents for RAG analysis.
4.  **🔄 Sync & Activate**:
    - Use the sidebar buttons to **"Rebuild KB Index"** and **"Sync Database"** to activate all intelligence layers.

---

## 📁 System Architecture

```text
src/
├── app/
│   ├── dashboard.py          # Central Router & Design Inversion
│   ├── static/               # Sentinel Design System (CSS/Assets)
│   └── tabs/                 # Modular Feature Controllers (Upload, ML, Agent, etc.)
├── agents/                   # LangGraph Orchestration & Tooling
├── ml/                       # Competitive benchmarking & PCA Logic
└── rag_sql/                  # Vector Persistence & NL-to-SQL Synthesis
```

---

## 📝 Configuration
Sentinel supports a flexible provider matrix. Configure via `.env`:

```bash
# Core
OPENAI_API_KEY=sk-...

# Local/Secure Providers
OLLAMA_BASE_URL=http://host.docker.internal:11434
LMSTUDIO_BASE_URL=http://host.docker.internal:1234
```

---

## 📄 Documentation
Comprehensive documentation is available in the [`documentation/`](./documentation) directory:
- 📘 [User Manual](./documentation/user_manual/SENTINEL_USER_MANUAL.md)
- 🔌 [Local LLM Guide](./documentation/design/LOCAL_LLM_GUIDE.md)
- 🏗️ [Technical Design](./documentation/design/SENTINEL_TECHNICAL_DESIGN.md)
- 📊 [Project Evaluation](./documentation/evaluation/SENTINEL_EVALUATION_REPORT.md)

---

## ⚖️ License
Distributed under the MIT License. See `LICENSE` for more information.

---
---
*Sentinel Fraud AI v1.1.0 - Advancing Financial Surveillance through Agentic Autonomy.*
