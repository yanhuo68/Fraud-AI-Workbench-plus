import streamlit as st
import pandas as pd
import numpy as np
from sklearn.decomposition import PCA

def render_ml_dashboard_tab():
    st.header("🔍 Anomaly Detection Dashboard")

    has_data = False
    df = None
    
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
        st.info("Please upload a CSV file in the 'Upload Data' tab to begin analysis.")
        return

    selected_ds_key = st.selectbox("Choose Dataset for Analysis", list(all_dataset_options.keys()), key="ml_dash_ds_select")
    
    # Auto-reset results if dataset changes
    if st.session_state.get("last_ml_dashboard_ds") != selected_ds_key:
        st.session_state.pop("ml_results", None)
        st.session_state["last_ml_dashboard_ds"] = selected_ds_key

    ds_type, ds_val = all_dataset_options[selected_ds_key]
    
    if ds_type == "df":
        df = ds_val
        has_data = True
    else:
        from rag_sql.sql_utils import run_sql_query
        try:
            df, _ = run_sql_query(f"SELECT * FROM {ds_val}")
            has_data = True
            st.success(f"Analysing database table: `{ds_val}`")
        except Exception as e:
            st.error(f"Failed to load table: {e}")
            return

    st.write(f"**Current Dataset**: {len(df)} rows, {len(df.columns)} columns")
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if not numeric_cols:
        st.warning("No numeric columns found in dataset.")
        return

    selected_features = st.multiselect("Select Features for Anomaly Detection", numeric_cols, default=numeric_cols)
    
    if selected_features:
        col_config1, col_config2 = st.columns(2)
        with col_config1:
            contamination = st.slider("Contamination (Expected Outlier Fraction)", 0.0, 0.5, 0.05)
        with col_config2:
            potential_targets = [c for c in df.columns if c.lower() in ["isfraud", "fraud", "class", "target", "fraudulent"]]
            default_target = potential_targets[0] if potential_targets else None
            target_col = st.selectbox("Target Column (for metrics, optional)", ["None"] + list(df.columns), index=list(df.columns).index(default_target) + 1 if default_target else 0)

        with st.expander("⚙️ Advanced Hyperparameters"):
            n_estimators = st.number_input("Number of Estimators", min_value=50, max_value=1000, value=200, step=50, key="ml_dash_n_est")
            random_state = st.number_input("Random State", value=42, key="ml_dash_rnd")

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🚀 Deploy Isolation Forest", use_container_width=True):
                from ml.models import train_isolation_forest, predict_iforest_scores
                X = df[selected_features].fillna(0)
                with st.spinner("Training Isolation Forest..."):
                    model = train_isolation_forest(X, contamination=contamination, n_estimators=n_estimators, random_state=random_state)
                    scores = predict_iforest_scores(model, X)
                    df["anomaly_score"] = scores
                    threshold = np.percentile(scores, 100 * (1 - contamination))
                    df["is_anomaly"] = (scores > threshold).astype(int)
                    st.session_state['ml_results'] = {
                        "model_type": "Isolation Forest",
                        "df": df,
                        "scores": scores,
                        "target_col": target_col,
                        "selected_features": selected_features
                    }
                    st.success("Isolation Forest Analysis Complete!")
                    st.rerun()

        with col_btn2:
            if st.button("🌲 Deploy Random Forest", use_container_width=True):
                if target_col == "None":
                    st.error("❌ **Error**: Random Forest (Supervised) requires a **Target Column**.")
                else:
                    from ml.models import train_random_forest, predict_rf_probabilities
                    X = df[selected_features].fillna(0)
                    y = df[target_col].fillna(0).astype(int)
                    with st.spinner("Training Random Forest..."):
                        model = train_random_forest(X, y)
                        probs = predict_rf_probabilities(model, X)
                        df["anomaly_score"] = probs
                        df["is_anomaly"] = (probs >= 0.5).astype(int)
                        st.session_state['ml_results'] = {
                            "model_type": "Random Forest",
                            "df": df,
                            "scores": probs,
                            "target_col": target_col,
                            "selected_features": selected_features
                        }
                        st.success("Random Forest Training & Prediction Complete!")
                        st.rerun()

        if "ml_results" in st.session_state:
            res = st.session_state['ml_results']
            model_type = res.get("model_type", "Isolation Forest")
            df_res = res["df"]
            scores = res["scores"]
            target_col = res["target_col"]
            selected_features = res["selected_features"]
            
            score_label = "Anomaly Score" if model_type == "Isolation Forest" else "Fraud Probability"
            status_map = {0: "Normal", 1: "Anomaly"} if model_type == "Isolation Forest" else {0: "Legitimate", 1: "Fraud"}
            
            st.markdown(f"### 📊 Analytical Results: {model_type}")

            if target_col != "None" and target_col in df_res.columns:
                from ml.compare_models import compute_unsupervised_metrics
                metrics = compute_unsupervised_metrics(scores, df_res[target_col])
                st.subheader("📊 Performance Synthesis")
                
                # Professional Metric Cards
                m_col1, m_col2, m_col3 = st.columns(3)
                with m_col1:
                    st.metric("Detection Precision @ K", f"{metrics['Precision@K']:.2%}")
                with m_col2:
                    st.metric("Anomalous Entities", metrics['Top-K Count'])
                with m_col3:
                    st.metric("Recall (Est.)", "N/A" if model_type == "Isolation Forest" else f"{metrics.get('Recall', 0):.2%}")
            
            st.subheader("🧬 Dimensional Anomaly Mapping (PCA)")
            
            import plotly.express as px
            pca = PCA(n_components=2)
            X_pca = pca.fit_transform(df_res[selected_features].fillna(0))
            viz_df = pd.DataFrame(X_pca, columns=["PCA1", "PCA2"])
            viz_df["Status"] = df_res["is_anomaly"].map(status_map)
            viz_df[score_label] = df_res["anomaly_score"]
            viz_df["Entity_ID"] = df_res.index # Optional: Add more metadata for hover
            
            fig_pca = px.scatter(
                viz_df, x="PCA1", y="PCA2", color="Status", 
                size=score_label, hover_data=["Status", score_label],
                color_discrete_map={"Normal": "#2563EB", "Anomaly": "#DC2626", "Legitimate": "#2563EB", "Fraud": "#DC2626"},
                template="plotly_white"
            )
            fig_pca.update_layout(
                margin=dict(l=0, r=0, t=30, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
            )
            st.plotly_chart(fig_pca, use_container_width=True)

            st.markdown("---")
            st.subheader("🔬 Tactical Feature Exploration")
            col_viz1, col_viz2 = st.columns(2)
            with col_viz1:
                x_axis = st.selectbox("X-Axis Feature", selected_features, index=0, key="ml_dash_x")
            with col_viz2:
                y_axis = st.selectbox("Y-Axis Feature", selected_features, index=min(1, len(selected_features)-1), key="ml_dash_y")
            
            if x_axis and y_axis:
                fig_feat = px.scatter(
                    df_res, x=x_axis, y=y_axis, color=df_res["is_anomaly"].map(status_map),
                    size="anomaly_score", hover_data=["anomaly_score"],
                    color_discrete_map={"Normal": "#2563EB", "Anomaly": "#DC2626", "Legitimate": "#2563EB", "Fraud": "#DC2626"},
                    template="plotly_white"
                )
                fig_feat.update_layout(
                    margin=dict(l=0, r=0, t=30, b=0),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                )
                st.plotly_chart(fig_feat, use_container_width=True)

            st.subheader(f"📋 Critical Intelligence: {status_map[1]} Detection")
            anomalies = df_res[df_res["is_anomaly"] == 1]
            st.write(f"Surveillance identified **{len(anomalies)}** potential threats from a pool of **{len(df_res)}** records.")
            st.dataframe(anomalies.head(20))
            
            st.write("---")
            col_dl1, col_dl2, col_dl3 = st.columns(3)
            with col_dl1:
                st.download_button("📥 Export Full Intel (CSV)", df_res.to_csv(index=False).encode('utf-8'), "sentinel_results_full.csv", "text/csv")
            with col_dl2:
                st.download_button("🔴 Export Threat List (CSV)", anomalies.to_csv(index=False).encode('utf-8'), "sentinel_threats.csv", "text/csv")
            with col_dl3:
                if st.button("🗑️ Purge Analysis", type="secondary"):
                    del st.session_state['ml_results']
                    st.rerun()
