import streamlit as st
from pathlib import Path
from agents.llm_router import get_available_llms
from rag_sql.knowledge_base import answer_kb_question, compare_rag_vs_no_rag
from rag_sql.rag_inspector import render_rag_context_inspector

def render_kb_chat_tab():
    st.header("📚 Knowledge-Base Chat")
    
    st.subheader("💡 Sample Questions")
    kb_sample_questions = [
        "Select a sample question...",
        "What are the common indicators of fraudulent transactions?",
        "Why are transfer + cash-out chains considered high risk?",
        "What fraud detection rules should be applied to online transactions?",
        "How do you identify account takeover fraud?",
        "What are the best practices for fraud prevention?",
        "Explain the difference between supervised and unsupervised fraud detection",
    ]
    selected_kb_sample = st.selectbox("Choose a sample question:", kb_sample_questions, key="kb_chat_sample")
    default_kb_question = "" if selected_kb_sample == kb_sample_questions[0] else selected_kb_sample

    kb_question = st.text_area("Ask the fraud knowledge-base", value=default_kb_question, height=100)

    col_llm, col_llm_ref = st.columns([4, 1])
    with col_llm:
        kb_llm = st.selectbox("LLM for KB answers", st.session_state.available_llms, key="kb_llm_select")
    with col_llm_ref:
        st.write("") # padding
        if st.button("🔄 Scan Local", key="scan_kb_llm"):
            st.session_state["available_llms"] = get_available_llms(include_local=True)
            st.rerun()

    if st.button("📚 Ask KB", key="kb_ask_btn"):
        if not kb_question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Querying knowledge-base..."):
                result = answer_kb_question(kb_question, llm_id=kb_llm, return_context=True, k=4)
            st.session_state["kb_last_result"] = result
            st.subheader("🧠 Answer")
            st.markdown(result["answer"])
            render_rag_context_inspector(result)

    elif "kb_last_result" in st.session_state:
        st.info("Showing last KB answer and context.")
        st.subheader("🧠 Answer")
        st.markdown(st.session_state["kb_last_result"]["answer"])
        render_rag_context_inspector(st.session_state["kb_last_result"])

    st.markdown("---")
    st.subheader("🆚 Compare RAG vs No-RAG")
    if st.button("Run Comparison (RAG vs No-RAG)"):
        if not kb_question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Running comparison..."):
                cmp = compare_rag_vs_no_rag(question=kb_question, llm_id=kb_llm, k=4)
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 📚 RAG Answer")
                st.success(cmp["rag_answer"])
            with col2:
                st.markdown("### 🧠 No-RAG Answer")
                st.warning(cmp["no_rag_answer"])
            st.markdown("### 🔎 RAG Context Inspector")
            render_rag_context_inspector({"contexts": cmp["contexts"], "answer": cmp["rag_answer"]})
