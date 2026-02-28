# Testing Sentinel Fraud AI

Sentinel features a multi-tiered testing strategy encompassing unit logic, integration workflows, and security audits.

## 🚀 Execution Guide

### Standard Run
Execute the full suite using the configured `pytest.ini`:
```bash
pytest
```

### Advanced Diagnostics
*   **Verbose Loop**: `pytest -v` (Detailed per-test status)
*   **Coverage Report**: `pytest --cov=src --cov-report=term-missing`
*   **Selective Triage**: 
    - `pytest tests/test_agents.py` (Agentic logic)
    - `pytest tests/test_ml_dashboard.py` (Detection models)
    - `pytest tests/test_sql_security.py` (Injection & RAG safety)

### 🐋 Testing via Docker (Recommended)
Isolate dependencies and system binaries:
```bash
docker compose run --entrypoint pytest fraud-lab
```

---

## 🏗️ Test Architecture

| Domain | Focus Area | Key File |
| :--- | :--- | :--- |
| **Agents** | Tool execution & LangGraph state | `tests/test_agents.py` |
| **ML/Surveillance** | PCA projections & Model validity | `tests/test_ml_dashboard.py` |
| **Data/Safety** | SQL sanitization & Ingestion | `tests/test_sql_security.py` |
| **Cognition** | Vector search & RAG grounding | `tests/test_pdf_ingestion.py` |
| **Media** | Whisper extraction logic (Mocked ffprobe) | `tests/test_media_transcription.py` |

---

## 🛠 Environmental Requirements
1.  **Mocked Dependencies**: Tests requiring LLM or System Binaries (FFmpeg) are automatically mocked using `unittest.mock`.
2.  **State Management**: Tests generate isolated SQLite databases in `data/db/` or temporary folders via `tmp_path`.
3.  **API Keys**: Ensure a valid `OPENAI_API_KEY` is present in `.env` for full end-to-end integration tests, or use `-m "not requires_llm"` to skip them.

---
*Testing Strategy Version: 1.2.0 | Sentinel Quality Engineering*
