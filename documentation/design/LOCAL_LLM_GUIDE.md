# 🔌 Local & Offline LLM Guide: Sentinel Fraud AI

Sentinel is designed with a "Local-First" philosophy for high-sensitivity financial investigations. This guide explains why you should consider local models and how to set them up.

---

## 🛡️ Why Use Local Models?

### 1. Data Sovereignty & Privacy
In fraud investigation, datasets often contain extremely sensitive Personally Identifiable Information (PII) and financial secrets. 
- **Cloud LLMs**: Data is sent to external servers (OpenAI/Anthropic).
- **Local LLMs**: Data **never leaves your machine or private network**. Total air-gapped security is possible.

### 2. Zero Operational Cost
Local models run on your own hardware (GPU or Apple Silicon). 
- **No Token Billing**: Perfect for large-scale RAG tasks where indexing thousands of documents would otherwise be expensive.

### 3. Reliability & Offline Access
Investigate even when internet access is unstable or restricted within secure facilities. Local models provide consistent latency and 100% uptime.

---

## 📥 How to Install a Local LLM

Sentinel supports **Ollama** (Recommended) and **LM Studio**.

### Option A: Ollama (Best for Mac/Linux)
1. **Download**: Visit [ollama.com](https://ollama.com) and install the application.
2. **Download a Model**: Open your terminal and run:
   ```bash
   ollama run llama3.1  # Recommended for reasoning
   ollama pull nomic-embed-text # Required for offline RAG
   ```
3. **Connect**: Sentinel will automatically detect Ollama if it is running on the default port (11434).

### Option B: LM Studio (Best for Windows/Visual exploration)
1. **Download**: Visit [lmstudio.ai](https://lmstudio.ai).
2. **Download a Model**: Search for `Meta-Llama-3` in the search bar and download a quantized version (e.g., Q4_K_M).
3. **Start the Server**:
   - Go to the **Local Server** tab (↔️ icon).
   - Select your model and click **Start Server**.
4. **Sentinel Setting**: In the Sentinel Sidebar, select "LM Studio" as your provider.

---

## ⚙️ Activating in Sentinel
1. Open the **Sidebar**.
2. Expand the **🌐 Offline / Local Mode** section.
3. Toggle **Enable Full Offline Mode**.
4. Use the **Scan for Local LLMs** button to refresh the available model list.
5. Select your desired model from the dropdowns in the SQL RAG or KB Chat tabs.

---
*Developed for Private, Secure, and Cost-Effective Financial Intelligence.*
