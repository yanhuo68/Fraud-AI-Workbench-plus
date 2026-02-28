import streamlit as st
from pathlib import Path
import re
from agents.llm_router import init_llm, get_available_llms
from rag_sql.sql_utils import run_sql_query
from rag_sql.knowledge_base import retrieve_with_scores

def render_sql_rag_tab():
    st.header("🧠 SQL RAG Assistant")

    st.markdown(
        "This assistant combines **SQL over your uploaded dataset** with **RAG knowledge** "
        "from docs (fraud rules, schema, model interpretation)."
    )
    
    available_tables = list(st.session_state.uploaded_tables.keys())
    if not available_tables and "uploaded_df" in st.session_state and st.session_state.uploaded_df is not None:
        available_tables = ["main_dataset"]
        if "main_dataset" not in st.session_state.uploaded_tables:
             st.session_state.uploaded_tables["main_dataset"] = "docs/data_schema.md"

    if not available_tables:
        st.warning("Upload at least one CSV file to query.")
        return

    # Function to generate sample questions for a table
    def generate_sample_questions(table_name):
        """Generate schema-aware sample questions for the selected table."""
        try:
            # Find schema path
            schema_path = st.session_state.uploaded_tables.get(table_name)
            schema_content = "Schema info not found."
            if schema_path and Path(schema_path).exists():
                schema_content = Path(schema_path).read_text()
            
            llm = init_llm(st.session_state.get("sql_rag_llm", st.session_state.get("available_llms", ["gpt-4o"])[0]))
            prompt = f"""You are a specialized fraud investigator. 
            Based on the schema for the table '{table_name}', generate 5-8 direct, single-step data-driven investigative questions (in Natural Language) that can be answered with SIMPLE SQL SELECT statements.
            Focus on anomaly detection, transaction patterns, and risk analysis.
            
            CONSTRAINT: 
            1. Do NOT generate questions that require complex multi-stage analysis or Common Table Expressions (CTEs).
            2. Output ONLY the Natural Language questions, NOT the SQL code.
            
            Schema:
            {schema_content}
            
            Return ONLY a valid JSON list of strings."""
            
            import json
            resp = llm.invoke(prompt)
            # Clean response for JSON parsing
            clean_json = re.search(r'(\[.*\])', resp.content, re.DOTALL).group(1)
            st.session_state.sql_rag_samples = json.loads(clean_json)
        except Exception as e:
            st.warning(f"Could not auto-generate questions: {e}")
            # Fallback to generic questions
            st.session_state.sql_rag_samples = [
                "What is the total number of records?",
                "How many entries have potential indicators of risk?",
                "Show the distribution of values in key numeric columns."
            ]
    
    # Callback for table selection change
    def on_table_change():
        """Triggered when a new table is selected."""
        new_table = st.session_state.sql_rag_table_selector
        if st.session_state.get("last_sql_rag_table") != new_table:
            st.session_state.last_sql_rag_table = new_table
            with st.spinner(f"Generating investigation prompts for {new_table}..."):
                generate_sample_questions(new_table)
    
    # Initialize last_sql_rag_table if not exists
    if "last_sql_rag_table" not in st.session_state:
        st.session_state.last_sql_rag_table = None
    
    # Table selector with auto-generation on change
    selected_table = st.selectbox(
        "Select table to query", 
        available_tables,
        key="sql_rag_table_selector",
        on_change=on_table_change
    )
    
    # Auto-generate on first load if no samples exist
    if "sql_rag_samples" not in st.session_state or st.session_state.get("last_sql_rag_table") != selected_table:
        st.session_state.last_sql_rag_table = selected_table
        with st.spinner(f"Generating investigation prompts for {selected_table}..."):
            generate_sample_questions(selected_table)

    st.subheader("💡 Investigation Prompts")
    
    # Manual refresh button (kept as requested)
    if st.button("🔄 Refresh Case Study Prompts"):
        with st.spinner("Regenerating investigation ideas..."):
            generate_sample_questions(selected_table)
            st.rerun()

    # 2. Sample question dropdown
    chosen_sample = st.selectbox("Pick a sample question:", ["-- Select --"] + st.session_state.sql_rag_samples)
    
    default_question = "" if chosen_sample == "-- Select --" else chosen_sample
    
    sql_question = st.text_area("Ask a data question (NL → SQL → Answer)", value=default_question, height=100)

    col_llm, col_llm_ref = st.columns([4, 1])
    with col_llm:
        sql_llm_id = st.selectbox("LLM for SQL planning & explanation", st.session_state.get("available_llms", []), key="sql_rag_llm")
    with col_llm_ref:
        st.write("") # padding
        if st.button("🔄 Scan Local", key="scan_sql_llm"):
            st.session_state["available_llms"] = get_available_llms(include_local=True)
            st.rerun()

    if st.button("🚀 Run SQL + RAG"):
        if not sql_question.strip():
            st.warning("Please enter a question.")
        else:
            schema_sections = []
            for table, path in st.session_state.uploaded_tables.items():
                if Path(path).exists():
                    schema_sections.append(Path(path).read_text())

            schema_sections.append("## PK/FK Summary\n")
            for table, meta in st.session_state.table_pkfk.items():
                schema_sections.append(f"- Table `{table}`: PK: {meta['primary_key']}")
                for fk in meta["foreign_keys"]:
                    schema_sections.append(f"  - FK: {fk[0]}.{fk[1]} → {fk[2]}.{fk[3]}")

            schema_text_from_all_tables = "\n\n".join(schema_sections)
            # --- V11: Smart Template Architecture ---
            from rag_sql.sql_templates import TemplateManager, TemplateType
            from rag_sql.sql_validator import extract_sql, validate_sql_with_details
            template_mgr = TemplateManager()
            
            # 1. Template Matching Phase (Local Optimized)
            extractor_prompt = f"""You are a SQL Parameter Extractor. verify the user's question against the schema and available templates.
            
            Schema:
            {schema_text_from_all_tables}
            
            Templates:
            1. BASIC_FILTER: Simple WHERE clause (e.g. amount > 1000). Params: table, column, operator, value.
            2. AGGREGATION: Group by X, Count/Sum Y. Params: table, group_col, agg_func, agg_col.
            3. TIME_SERIES: Count over time. Params: table, time_col.
            4. COMPLEX: Any question requiring Joins, Subqueries, or logic not covered above.
            
            Question: "{sql_question}"
            
            Return ONLY a valid JSON object matching this schema:
            {{ "template_id": "enum", "parameters": {{ ... }} }}
            """
            
            final_sql_text = None
            final_raw_output = None
            is_cloud_fallback = False
            
            start_model = sql_llm_id
            
            # Smart Detection: Skip template matching if user selected a Cloud LLM directly
            is_cloud_model = start_model.startswith(("openai:", "google:", "anthropic:", "deepseek:"))
            
            if is_cloud_model:
                # User explicitly chose Cloud - use direct generation
                with st.spinner(f"Generating SQL with {start_model}..."):
                    try:
                        cloud_llm = init_llm(start_model)
                        cloud_prompt = f"""You are an Expert SQL Generator.
                        Question: {sql_question}
                        Schema: {schema_text_from_all_tables}
                        Dialect: SQLite.
                        
                        CRITICAL INSTRUCTIONS:
                        1. Return ONLY the SQL wrapped in <query>...</query> tags.
                        2. Use ONLY tables/columns explicitly listed in the Schema. Do NOT hallucinate columns like 'transaction_id' if they don't exist.
                        3. If counting records across multiple tables, use 'SELECT COUNT(*) FROM table' and UNION ALL the counts, DO NOT select specific columns.
                        4. PREFERENCE: Use Subqueries/JOINs over CTEs.
                        """
                        resp = cloud_llm.invoke(cloud_prompt, config={"timeout": 60})
                        final_raw_output = resp.content
                        final_sql_text = extract_sql(final_raw_output)
                    except Exception as cloud_e:
                        st.error(f"❌ Cloud LLM failed: {cloud_e}")
                        return
            else:
                # Local LLM - use Template Matching
                with st.spinner(f"Analyzing Request ({start_model})..."):
                    try:
                        # Step A: Attempt Extraction
                        llm = init_llm(start_model)
                        extraction_response = llm.invoke(extractor_prompt)
                        import json
                        # Robust JSON cleanup
                        try:
                            clean_json_match = re.search(r'(\{.*\})', extraction_response.content, re.DOTALL)
                            if not clean_json_match:
                                raise ValueError("NO_JSON_FOUND")
                            clean_json = clean_json_match.group(1)
                            params = json.loads(clean_json)
                        except Exception as json_e:
                            raise ValueError(f"JSON Parsing Failed: {json_e}")
                        
                        template_id_str = params.get("template_id", "complex").lower()
                        
                        # Step B: Branching Logic
                        if template_id_str == "complex":
                            raise ValueError("COMPLEX_LOGIC_DETECTED")
                        
                        # Step C: Safe Generation (Python)
                        final_sql_text = template_mgr.generate_sql(params)
                        final_raw_output = f"Matched Template: {template_id_str}\nParams: {params}"
                        st.success(f"✅ matched Template: {template_id_str}")
                        
                    except Exception as e:
                        # Step D: Cloud Fallback (V10 logic preserved but triggered by complexity/failure)
                        is_cloud_fallback = True
                        fallback_reason = str(e)
                        
                        # Determine Fallback Model
                        cloud_models = get_available_llms(include_local=False)
                        fallback_model = cloud_models[0] if cloud_models else "openai:gpt-4o-mini"
                        
                        st.warning(f"⚠️ Local LLM failed ({fallback_reason}). Switching to Cloud Intelligence ({fallback_model})...")
                        
                        try:
                            # Fallback to pure generation with strong model
                            cloud_llm = init_llm(fallback_model)
                            fallback_prompt = f"""You are an Expert SQL Generator.
                            Question: {sql_question}
                            Schema: {schema_text_from_all_tables}
                            Dialect: SQLite.
                            
                            CRITICAL INSTRUCTIONS:
                            1. Return ONLY the SQL wrapped in <query>...</query> tags.
                            2. Use ONLY tables/columns explicitly listed in the Schema. Do NOT hallucinate columns like 'transaction_id' if they don't exist.
                            3. If counting records across multiple tables, use 'SELECT COUNT(*) FROM table' and UNION ALL the counts, DO NOT select specific columns.
                            4. PREFERENCE: Use Subqueries/JOINs over CTEs.
                            """
                            resp = cloud_llm.invoke(fallback_prompt, config={"timeout": 60})
                            final_raw_output = resp.content
                            final_sql_text = extract_sql(final_raw_output)
                        except Exception as cloud_e:
                            st.error(f"❌ Cloud Fallback failed: {cloud_e}")
                            return

                # --- Strict SQL Security Filter ---
                # Check for None first
                if not final_sql_text:
                    st.error("❌ Failed to generate SQL (No output from Template or Cloud).")
                    return

                is_valid, error_msg, security_trace = validate_sql_with_details(final_sql_text)
                if not is_valid:
                    st.error(f"⚠️ **Security Violation**: {error_msg}")
                    with st.expander("🔬 Security Trace (Debug)"):
                        st.markdown("**Analyzed Query:**")
                        st.code(final_sql_text)
                        st.markdown("**Trace Log:**")
                        st.table(security_trace)
                    return
                
                # If we get here, it's valid!
            
            st.subheader("🧾 Generated SQL")
            st.code(final_sql_text, language="sql")
            
            if not any(tbl.lower() in final_sql_text.lower() for tbl in list(st.session_state.uploaded_tables.keys())):
                st.warning("⚠️ Unknown table in SQL. Please check schema.")
                return

            try:
                df_sql, _ = run_sql_query(final_sql_text)
                st.subheader(f"📊 SQL Result (rows: {len(df_sql)})")
                st.dataframe(df_sql.head(50))
                table_text = df_sql.to_markdown(index=False) if not df_sql.empty else "NO_ROWS"
            except Exception as e:
                st.error(f"❌ SQL Execution failed: {e}")
                return

            # Removed unused context retrieval to prevent confusion/hallucination
            # kb_context_items = retrieve_with_scores(sql_question, k=3) ...

            explanation_prompt = f"""You are a Senior Fraud Analytics Specialist reporting to the Risk Management Director.
            Analyze the SQL Query Result to provide deep, actionable intelligence.
            
            User Question: {sql_question}
            SQL Result Data:
            {table_text}
            
            ANALYSIS FRAMEWORK:
            1. **Statistical Analysis**: Calculate key metrics (totals, averages, percentiles, outliers)
            2. **Pattern Recognition**: Identify trends, anomalies, clusters, or correlations
            3. **Risk Assessment**: Assign risk levels (Critical/High/Medium/Low) with justification
            4. **Comparative Context**: Compare against typical baselines or expected behavior
            5. **Root Cause Hypothesis**: Propose likely explanations for observed patterns
            
            OUTPUT FORMAT (Markdown):
            
            ### 📊 Executive Summary
            [2-3 sentences with specific numbers, percentages, and risk level. Example: "Analysis of 1,247 transactions reveals 23 high-risk cases (1.8%) exceeding $50K threshold. Critical pattern detected: 15 accounts show velocity spikes >300% above baseline."]
            
            ### 🔍 Detailed Findings
            
            #### Statistical Overview
            - Total Records: [X]
            - Key Metric 1: [Value with context, e.g., "Average transaction: $X (σ=$Y)"]
            - Key Metric 2: [Percentile analysis if relevant]
            - Distribution: [Describe skew, outliers, clusters]
            
            #### Risk Breakdown
            | Risk Level | Count | % of Total | Key Characteristics |
            |------------|-------|------------|---------------------|
            | 🔴 Critical | X | Y% | [Brief description] |
            | 🟠 High | X | Y% | [Brief description] |
            | 🟡 Medium | X | Y% | [Brief description] |
            
            #### Pattern Analysis
            - **Trend 1**: [Describe with numbers]
            - **Anomaly 1**: [Specific observation with impact]
            - **Correlation**: [If multiple variables, describe relationships]
            
            ### 🎯 Recommended Actions
            
            **Immediate (0-24 hours)**
            1. [Specific action with target, e.g., "Freeze 5 accounts with transaction velocity >500%"]
            2. [Investigation step]
            
            **Short-term (1-7 days)**
            1. [Process improvement]
            2. [Monitoring enhancement]
            
            **Strategic (Ongoing)**
            1. [Policy or system change]
            
            ### ⚠️ Limitations & Caveats
            - [Data quality issues if any]
            - [Assumptions made]
            - [Recommended additional analysis]
            
            CRITICAL RULES:
            - Use ONLY the data provided - do NOT hallucinate numbers
            - If data is empty, state "No suspicious activity detected matching criteria"
            - Do NOT output SQL code or technical jargon
            - Focus on BUSINESS IMPACT and ACTIONABLE intelligence
            """
            # Initialize LLM for insights generation (reuse the selected model)
            llm = init_llm(sql_llm_id)
            with st.spinner("Generating insights..."):
                explanation = llm.invoke(explanation_prompt).content
            st.subheader("🧠 AI Insights")
            st.markdown(explanation)


