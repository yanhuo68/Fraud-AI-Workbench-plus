import streamlit as st
import pandas as pd

def render_introduction_tab():
    # Hero Intro
    st.markdown("""
    <div style='background: rgba(30, 58, 138, 0.03); padding: 30px; border-radius: 12px; border-left: 5px solid #1E3A8A; margin-bottom: 30px;'>
        <h2 style='margin-top: 0; color: #1E3A8A;'>🛡️ Sentinel Intelligence: Command & Control</h2>
        <p style='font-size: 1.1rem; line-height: 1.6; color: #374151;'>
        The <b>Sentinel Fraud AI Workbench</b> is an enterprise-grade surveillance ecosystem. By synthesizing 
        <b>High-Fidelity Machine Learning</b>, <b>Autonomous Agent reasoning</b>, and <b>Vector-Grounding (RAG)</b>, 
        Sentinel provides a unified theater for detecting, investigating, and documenting financial threats.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick Start Cards - Refined for actual flow
    st.header("🏁 Strategic Deployment Roadmap")
    
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.markdown("""
        <div style='background: #FFFFFF; padding: 20px; border-radius: 12px; height: 210px; border: 1px solid rgba(0, 0, 0, 0.08); box-shadow: 0 2px 4px rgba(0,0,0,0.02);'>
            <h3 style='color: #1E3A8A; margin-top: 0;'>01. Data Infiltration</h3>
            <ul style='color: #4B5563; font-size: 0.9rem; padding-left: 20px;'>
                <li><b>CSV & SQL</b>: Batch upload or direct script execution.</li>
                <li><b>Media Assets</b>: Auto-transcribe investigation audio/video.</li>
                <li><b>Schema Sync</b>: Live database entity relationship mapping.</li>
            </ul>
            <p style='font-weight: bold; color: #2563EB; margin-bottom: 0;'>Module: 📁 Upload Data</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("") # Spacer

        st.markdown("""
        <div style='background: #FFFFFF; padding: 20px; border-radius: 12px; height: 210px; border: 1px solid rgba(0, 0, 0, 0.08); box-shadow: 0 2px 4px rgba(0,0,0,0.02);'>
            <h3 style='color: #1E3A8A; margin-top: 0;'>03. Cognitive Analysis</h3>
            <ul style='color: #4B5563; font-size: 0.9rem; padding-left: 20px;'>
                <li><b>SQL RAG</b>: Query data in NL with AI-driven insights.</li>
                <li><b>Policy Grounding</b>: Answer questions using fraud rule docs.</li>
                <li><b>Verification</b>: Side-by-side RAG vs. standard LLM comparison.</li>
            </ul>
            <p style='font-weight: bold; color: #2563EB; margin-bottom: 0;'>Modules: 🧠 SQL RAG | 📚 KB Chat</p>
        </div>
        """, unsafe_allow_html=True)

    with row1_col2:
        st.markdown("""
        <div style='background: #FFFFFF; padding: 20px; border-radius: 12px; height: 210px; border: 1px solid rgba(0, 0, 0, 0.08); box-shadow: 0 2px 4px rgba(0,0,0,0.02);'>
            <h3 style='color: #1E3A8A; margin-top: 0;'>02. Pattern Recognition</h3>
            <ul style='color: #4B5563; font-size: 0.9rem; padding-left: 20px;'>
                <li><b>Anomaly Detection</b>: Interactive Isolation Forest mapping.</li>
                <li><b>Model Warroom</b>: Evaluate 6 models side-by-side.</li>
                <li><b>Interactive Viz</b>: Tactical Plotly PCA exploration.</li>
            </ul>
            <p style='font-weight: bold; color: #2563EB; margin-bottom: 0;'>Modules: 📈 ML Dashboard | 📊 Model Comp</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("") # Spacer

        st.markdown("""
        <div style='background: #FFFFFF; padding: 20px; border-radius: 12px; height: 210px; border: 1px solid rgba(0, 0, 0, 0.08); box-shadow: 0 2px 4px rgba(0,0,0,0.02);'>
            <h3 style='color: #1E3A8A; margin-top: 0;'>04. Agentic Recon</h3>
            <ul style='color: #4B5563; font-size: 0.9rem; padding-left: 20px;'>
                <li><b>Investigation Agents</b>: Autonomous multi-step deep dives.</li>
                <li><b>Workflow Replay</b>: Watch agent logic traces frame-by-frame.</li>
                <li><b>Logic Maps</b>: Visual Mermaid maps of internal reasoning.</li>
            </ul>
            <p style='font-weight: bold; color: #2563EB; margin-bottom: 0;'>Modules: 🤖 Agents | 🗺️ Workflows</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    st.header("🔬 Technological Arsenal")
    feature_tabs = st.tabs(["📊 Analytics", "🤖 Cognitive", "📡 Surveillance", "🔐 Protocol"])
    
    with feature_tabs[0]:
        st.markdown("""
        ### Strategic Data Management
        - **Live SQL Execution**: Test and deploy SQLite scripts directly within the workbench.
        - **Dynamic ERD Generation**: Reverse-engineer database schemas into visual entity diagrams.
        - **Transcription Engine**: Whisper-powered extraction of evidence from media artifacts.
        """)
    
    with feature_tabs[1]:
        st.markdown("""
        ### AI & Orchestration
        - **Model Comparison Suite**: Comparative evaluation of Logistic Regression, SVM, Random Forest, XGBoost, LightGBM, and Isolation Forest.
        - **LangGraph Integration**: State-managed agentic workflows that remember context and previous findings.
        - **Multi-Cloud/Local Support**: Unified router for OpenAI, DeepSeek, Google, and Ollama.
        """)
    
    with feature_tabs[2]:
        st.markdown("""
        ### Visualization & Logic
        - **Interactive Plotly Dashboards**: Deep-dive into PCA dimensions and tactical feature clusters.
        - **Execution Player**: Step-through visual replays of agent "thinking" phases.
        - **Strategic Export**: Download PNGs of ERDs and Workflows for institutional reporting.
        """)
    
    with feature_tabs[3]:
        st.markdown("""
        ### Governance & Privacy
        - **Full Air-Gap Compatibility**: Deploy locally with LM Studio or Ollama for sensitive cases.
        - **Vector Persistence**: AES-level indexing of local fraud policies and documentation.
        - **Purge Protocols**: One-click deletion of datasets and temporary files for security compliance.
        """)
    
    st.markdown("---")
    st.info("👈 **Tactical Operation**: Use the primary navigation sidebar to deploy specific modules. Start with **📁 Upload Data** to establish your operational baseline.")
