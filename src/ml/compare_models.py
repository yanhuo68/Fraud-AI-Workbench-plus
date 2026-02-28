# ml/compare_models.py

import streamlit as st
import pandas as pd
import numpy as np

from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve
)
from sklearn.ensemble import IsolationForest, RandomForestClassifier, GradientBoostingClassifier
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

import matplotlib.pyplot as plt
from io import BytesIO

from agents.llm_router import init_llm
from ml.report_generator import generate_model_comparison_pdf


def compute_supervised_metrics(model, X_test, y_test):
    prob = model.predict_proba(X_test)[:, 1]
    pred = (prob >= 0.5).astype(int)

    return {
        "Precision": precision_score(y_test, pred, zero_division=0),
        "Recall": recall_score(y_test, pred, zero_division=0),
        "F1": f1_score(y_test, pred, zero_division=0),
        "AUC": roc_auc_score(y_test, prob),
        "Confusion Matrix": confusion_matrix(y_test, pred),
        "proba": prob,  # keep for ROC
    }


def compute_unsupervised_metrics(scores, y_true):
    k = max(1, int(0.01 * len(scores)))  # top 1% anomalies
    idx = np.argsort(scores)[::-1][:k]
    precision_at_k = float(np.mean(y_true.iloc[idx] == 1))

    return {
        "Precision@K": precision_at_k,
        "Top-K Count": k,
    }


def run_model_comparison():
    st.title("📊 Model Comparison Dashboard")

    # Combined Dataset Selector
    all_dataset_options = {}
    
    # 1. Add single uploaded file if exists
    if "uploaded_df" in st.session_state and st.session_state.uploaded_df is not None:
        ds_name = st.session_state.get("current_ds_name", "Recently Uploaded CSV")
        all_dataset_options[f"📂 {ds_name} (Active CSV)"] = ("df", st.session_state.uploaded_df)
    
    # 2. Add database tables (filter to only show CSV-originated ones)
    if "uploaded_tables" in st.session_state and st.session_state.uploaded_tables:
        csv_tables = st.session_state.get("csv_only_tables", set())
        for t in st.session_state.uploaded_tables.keys():
            if t in csv_tables:
                all_dataset_options[f"🗄️ {t} (Database Table)"] = ("table", t)
            
    if not all_dataset_options:
        st.warning("Please upload dataset in the Upload Data tab first.")
        return

    selected_ds_key = st.selectbox("Choose Dataset for Comparison", list(all_dataset_options.keys()), key="model_comp_ds_select")
    
    # Auto-reset results if dataset changes
    if st.session_state.get("last_model_comp_ds") != selected_ds_key:
        st.session_state.pop("model_comp_results", None)
        st.session_state.pop("model_comp_llm_text", None)
        st.session_state["last_model_comp_ds"] = selected_ds_key

    ds_type, ds_val = all_dataset_options[selected_ds_key]
    
    if ds_type == "df":
        df = ds_val.copy()
        has_data = True
    else:
        from rag_sql.sql_utils import run_sql_query
        try:
            df, _ = run_sql_query(f"SELECT * FROM {ds_val}")
            has_data = True
            st.success(f"Benchmark source: Database table `{ds_val}`")
        except Exception as e:
            st.error(f"Failed to load table: {e}")
            return
    
    # 🎯 Target Column Selection
    st.divider()
    st.subheader("🎯 Configure Analysis Target")
    
    # Auto-detect as a suggestion
    potential_targets = [c for c in df.columns if c.lower() in ["isfraud", "fraud", "class", "target", "fraudulent"]]
    default_target = potential_targets[0] if potential_targets else df.columns[-1]
    
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        target_col = st.selectbox(
            "Select the Fraud Indicator Column (Target)", 
            options=df.columns, 
            index=list(df.columns).index(default_target) if default_target in df.columns else 0,
            help="This column will be used as the ground truth label for benchmarking."
        )
    with col_t2:
        fraud_count = (df[target_col] == 1).sum() if target_col in df.columns else 0
        fraud_rate = (fraud_count / len(df)) * 100 if len(df) > 0 else 0
        st.metric("Fraud Presence", f"{fraud_rate:.2f}%", f"{fraud_count} cases")
    
    if df[target_col].nunique() < 2:
        st.error(f"❌ **Error**: Selected target column `{target_col}` must have at least 2 unique values (e.g., 0 and 1) for classification.")
        return

    # Basic preprocessing
    df = df.fillna(0)
    
    # Select only numeric columns for features
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Remove target from numeric columns if present
    if target_col in numeric_cols:
        numeric_cols.remove(target_col)
    
    if not numeric_cols:
        st.error("No numeric features found in the dataset. ML models require numeric data.")
        st.info(f"Available columns: {list(df.columns)}")
        st.info("Please ensure your dataset has numeric features for model training.")
        return
    
    st.info(f"Using {len(numeric_cols)} numeric features for model training.")
    
    # Show which columns were excluded
    all_cols = set(df.columns) - {target_col}
    excluded_cols = all_cols - set(numeric_cols)
    if excluded_cols:
        with st.expander("ℹ️ Non-numeric columns excluded from training"):
            st.write(f"The following {len(excluded_cols)} columns were excluded (non-numeric):")
            st.write(list(excluded_cols))
    
    X = df[numeric_cols]
    y = df[target_col]

    # Dataset summary for report
    dataset_summary = {
        "Rows": len(df),
        "Fraud Rate": f"{(y.mean() * 100):.3f}%",
        "Num Features": X.shape[1],
    }

    # Sampling for very large datasets to prevent hangs (SVM/LOF are O(n^2))
    # We increase the limit to 100k since the user noted it worked well for large files before.
    if len(df) > 100000:
        st.warning(f"⚠️ Dataset is very large ({len(df)} rows). Sampling 100,000 rows for performance.")
        if y.nunique() > 1:
            _, X_sample, _, y_sample = train_test_split(X, y, test_size=100000, stratify=y, random_state=42)
        else:
            X_sample = X.sample(100000, random_state=42)
            y_sample = y.loc[X_sample.index]
        X_train, X_test, y_train, y_test = train_test_split(X_sample, y_sample, test_size=0.2, random_state=42, stratify=y_sample)
        dataset_summary["Note"] = "Analysis performed on a sample of 100,000 rows due to dataset size."
    else:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # --- Run Comparison Logic ---
    st.divider()
    
    # Initialize session state for persistent results
    if "model_comp_results" not in st.session_state:
        st.session_state["model_comp_results"] = None

    col_btn, col_info = st.columns([1, 2])
    with col_btn:
        run_trigger = st.button("🚀 Run Model Comparison", type="primary", use_container_width=True)
    with col_info:
        if st.session_state["model_comp_results"]:
            st.success("✅ Results available from previous run.")
        else:
            st.info("Click the button to start training and evaluation.")

    if run_trigger:
        results = {}

        with st.status("🚀 Training and evaluating all models...") as status:
            try:
                # ---------- Supervised models ----------
                status.write("Training Random Forest...")
                rf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
                rf.fit(X_train, y_train)
                results["Random Forest"] = compute_supervised_metrics(rf, X_test, y_test)

                status.write("Training Gradient Boosting...")
                gb = GradientBoostingClassifier(random_state=42)
                gb.fit(X_train, y_train)
                results["Gradient Boosting"] = compute_supervised_metrics(gb, X_test, y_test)

                status.write("Training Logistic Regression...")
                lr = LogisticRegression(max_iter=1000)
                lr.fit(X_train, y_train)
                results["Logistic Regression"] = compute_supervised_metrics(lr, X_test, y_test)

                # ---------- Unsupervised models ----------
                status.write("Training Isolation Forest...")
                if_model = IsolationForest(contamination=y.mean() if y.mean() > 0 else 0.01, random_state=42, n_jobs=-1)
                if_model.fit(X_train)
                if_scores = -if_model.decision_function(X_test)
                results["Isolation Forest"] = compute_unsupervised_metrics(if_scores, y_test)

                status.write("Training Local Outlier Factor...")
                lof = LocalOutlierFactor(n_neighbors=20, novelty=True, n_jobs=-1)
                lof.fit(X_train)
                lof_scores = -lof.score_samples(X_test)
                results["Local Outlier Factor"] = compute_unsupervised_metrics(lof_scores, y_test)

                status.write("Training One-Class SVM...")
                oc = OneClassSVM(kernel="rbf", gamma="auto")
                oc.fit(X_train)
                oc_scores = -oc.score_samples(X_test)
                results["One-Class SVM"] = compute_unsupervised_metrics(oc_scores, y_test)
                
                status.update(label="✅ All models trained successfully!", state="complete", expanded=False)

                # Store complex objects + persistent data
                st.session_state["model_comp_results"] = {
                    "results": results,
                    "supervised_data": [("Random Forest", rf), ("Gradient Boosting", gb), ("Logistic Regression", lr)],
                    "y_test": y_test,
                }
                # Clear previous LLM interpretation if new run
                if "model_comp_llm_text" in st.session_state:
                    del st.session_state["model_comp_llm_text"]

            except Exception as e:
                st.error(f"Error during model training: {e}")
                return
    else:
        # Load cached if exists
        pinned = st.session_state["model_comp_results"]
        if pinned:
            results = pinned["results"]
            # we need to reconstruct variables for the rest of the script
            # but wait, let's just make sure the rest of the script is inside the if or handles it
            pass
        else:
            return # Don't proceed if no results and no trigger

    # If we have results (either from this run or previous)
    if st.session_state["model_comp_results"]:
        cached = st.session_state["model_comp_results"]
        results = cached["results"]
        supervised_data = cached["supervised_data"]
        y_test_cached = cached["y_test"]

        # ---------- Display comparison ----------
        st.subheader("📊 Model Performance Comparison")
        # For display, drop the 'proba' arrays and 'Confusion Matrix' (can't serialize 2D arrays)
        display_results = {}
        for model_name, metrics in results.items():
            display_results[model_name] = {
                k: v for k, v in metrics.items() if k not in ("proba", "Confusion Matrix")
            }

        st.dataframe(pd.DataFrame(display_results).T, use_container_width=True)
    
    # Add detailed explanation
    st.markdown("""
    **📖 Understanding the Metrics:**
    
    **Supervised Models** (Random Forest, Gradient Boosting, Logistic Regression):
    - **Precision**: Of all transactions flagged as fraud, what % were actually fraud?
      - *High precision* = Few false alarms (good for customer experience)
      - *Formula*: True Positives / (True Positives + False Positives)
    
    - **Recall (Sensitivity)**: Of all actual fraud cases, what % did we catch?
      - *High recall* = Catch most fraud (good for loss prevention)
      - *Formula*: True Positives / (True Positives + False Negatives)
    
    - **F1 Score**: Harmonic mean of Precision and Recall (balanced metric)
      - *High F1* = Good balance between precision and recall
      - *Range*: 0.0 (worst) to 1.0 (perfect)
    
    - **AUC (Area Under ROC Curve)**: Overall model discrimination ability
      - *0.5* = Random guessing
      - *0.7-0.8* = Acceptable
      - *0.8-0.9* = Excellent
      - *>0.9* = Outstanding
    
    **Unsupervised Models** (Isolation Forest, LOF, One-Class SVM):
    - **Precision@K**: Of the top K most anomalous transactions, what % were actually fraud?
      - *K* = Top 1% of transactions ranked by anomaly score
      - *Higher is better* = Model correctly identifies fraud in top-ranked anomalies
      - *Use case*: When you can only review a limited number of transactions
    
    **💡 Which metric matters most?**
    - **Precision-focused**: Use when false alarms are costly (customer friction, review costs)
    - **Recall-focused**: Use when missing fraud is costly (financial losses, regulatory issues)
    - **F1-focused**: Use when you need a balanced approach
    - **AUC-focused**: Use for overall model quality assessment
    """)


    # ---------- ROC Curves ----------
    st.subheader("📈 ROC Curves (Supervised Models)")

    fig = plt.figure(figsize=(7, 4))
    for name, model in supervised_data:
        prob = results[name]["proba"]
        fpr, tpr, _ = roc_curve(y_test_cached, prob)
        plt.plot(fpr, tpr, label=name)

    plt.plot([0, 1], [0, 1], "--", color="gray", label="Random Classifier")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curves - Model Comparison")
    plt.legend()
    plt.grid(True, alpha=0.3)
    st.pyplot(fig)
    
    # Add detailed explanation
    st.markdown("""
    **📖 How to Interpret ROC Curves:**
    
    The **ROC (Receiver Operating Characteristic) curve** shows the trade-off between detecting fraud (True Positive Rate) 
    and incorrectly flagging legitimate transactions (False Positive Rate) at different classification thresholds.
    
    **Key Points:**
    - **Y-axis (True Positive Rate/Recall)**: Percentage of actual fraud cases correctly identified
    - **X-axis (False Positive Rate)**: Percentage of legitimate transactions incorrectly flagged as fraud
    - **Diagonal dashed line**: Represents a random classifier (50% accuracy)
    - **Curve position**: The closer a curve is to the top-left corner, the better the model
    - **AUC (Area Under Curve)**: Perfect model = 1.0, Random model = 0.5
    
    **What to look for:**
    - ✅ **Best model**: Curve that rises steeply and stays close to the top-left corner
    - ✅ **High AUC**: Values above 0.9 indicate excellent performance
    - ⚠️ **Trade-offs**: Moving along a curve means adjusting the threshold - higher TPR = more fraud caught but also more false alarms
    
    **Business Impact:**
    - **High threshold** (left side): Fewer false alarms, but miss some fraud → Lower operational costs
    - **Low threshold** (right side): Catch more fraud, but more false alarms → Higher review costs
    """)


    # ---------- LLM Interpretation ----------
    st.subheader("🧠 LLM Interpretation of Results")

    llm = init_llm(st.session_state.get("selected_llm", "openai:gpt-4o-mini"))

    results_md = pd.DataFrame(display_results).T.to_markdown()

    summary_prompt = f"""
    You are a senior fraud analytics and ML expert.

    Below is a model comparison table for fraud detection:

    {results_md}

    Dataset summary:
    - Rows: {dataset_summary["Rows"]}
    - Fraud Rate: {dataset_summary["Fraud Rate"]}
    - Num Features: {dataset_summary["Num Features"]}

    Using the guidelines in the fraud knowledge-base (e.g., ml_evaluation_metrics, fraud_risk_rules, model_interpretation),
    provide a concise but rich report that explains:

    1. Which supervised model performs best and why.
    2. How the anomaly detection models (Isolation Forest, LOF, One-Class SVM) should be interpreted.
    3. Trade-offs between false positives and false negatives.
    4. A recommendation for which model(s) to use in production and how to combine them.

    Use clear headings and bullet points.
    """

    # Check if we already have interpretation
    if "model_comp_llm_text" not in st.session_state:
        with st.spinner("Generating analysis with LLM..."):
            try:
                llm_response = llm.invoke(summary_prompt)
                llm_text = llm_response.content
                st.session_state["model_comp_llm_text"] = llm_text
            except Exception as e:
                st.error(f"LLM analysis failed: {e}")
                llm_text = f"Analysis could not be generated: {e}"
                st.session_state["model_comp_llm_text"] = llm_text

    llm_text = st.session_state["model_comp_llm_text"]
    st.markdown(llm_text)

    # Store for PDF generation
    st.session_state["model_comparison_results"] = display_results
    st.session_state["model_comparison_dataset_summary"] = dataset_summary
    st.session_state["model_comparison_llm_text"] = llm_text
    st.session_state["model_comparison_roc_fig"] = fig

    # ---------- PDF Export ----------
    st.subheader("📄 Export Model Comparison Report")
    
    # Author input
    author_name = st.text_input(
        "Report Author",
        value="Fraud Analytics Team",
        help="Enter the name of the person or team generating this report"
    )

    if st.button("📥 Generate PDF Report"):
        with st.spinner("Generating PDF report..."):
            # Create PDF in a temp buffer, then offer as download
            tmp_path = "data/reports/model_comparison_report.pdf"
            pdf_path = generate_model_comparison_pdf(
                results=display_results,
                roc_fig=fig,
                dataset_summary=dataset_summary,
                llm_text=llm_text,
                output_path=tmp_path,
                author=author_name,
            )
            # Read back into memory
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()

        st.success("PDF report generated.")
        st.download_button(
            label="⬇️ Download Model Comparison Report (PDF)",
            data=pdf_bytes,
            file_name="model_comparison_report.pdf",
            mime="application/pdf",
        )
