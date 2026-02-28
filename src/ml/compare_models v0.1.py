# ml/compare_models.py

import streamlit as st
import pandas as pd
import numpy as np

from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix
)
from sklearn.ensemble import IsolationForest, RandomForestClassifier, GradientBoostingClassifier
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.linear_model import LogisticRegression

import matplotlib.pyplot as plt

from agents.llm_router import init_llm


def compute_supervised_metrics(model, X_test, y_test):
    prob = model.predict_proba(X_test)[:, 1]
    pred = (prob >= 0.5).astype(int)

    return {
        "Precision": precision_score(y_test, pred, zero_division=0),
        "Recall": recall_score(y_test, pred, zero_division=0),
        "F1": f1_score(y_test, pred, zero_division=0),
        "AUC": roc_auc_score(y_test, prob),
        "Confusion Matrix": confusion_matrix(y_test, pred)
    }


def compute_unsupervised_metrics(scores, y_true):
    # Convert anomaly scores to ranking
    k = int(0.01 * len(scores))  # top 1% anomalies
    idx = np.argsort(scores)[::-1][:k]
    precision_at_k = np.mean(y_true.iloc[idx] == 1)

    return {
        "Precision@K": precision_at_k,
        "Top-K Count": k
    }


def run_model_comparison():
    st.title("📊 Model Comparison Dashboard")

    if "uploaded_df" not in st.session_state:
        st.warning("Please upload dataset in the first tab.")
        return

    df = st.session_state.uploaded_df.copy()

    if "isFraud" not in df.columns:
        st.error("Dataset must contain `isFraud`.")
        return

    # Basic preprocessing
    df = df.fillna(0)
    X = df.drop(columns=["isFraud"])
    y = df["isFraud"]

    # Split
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    st.subheader("📌 Training Models...")

    results = {}

    # -----------------------------------------
    # 1. Random Forest
    # -----------------------------------------
    rf = RandomForestClassifier(n_estimators=200)
    rf.fit(X_train, y_train)
    results["Random Forest"] = compute_supervised_metrics(rf, X_test, y_test)

    # -----------------------------------------
    # 2. Gradient Boosting
    # -----------------------------------------
    gb = GradientBoostingClassifier()
    gb.fit(X_train, y_train)
    results["Gradient Boosting"] = compute_supervised_metrics(gb, X_test, y_test)

    # -----------------------------------------
    # 3. Logistic Regression
    # -----------------------------------------
    lr = LogisticRegression(max_iter=2000)
    lr.fit(X_train, y_train)
    results["Logistic Regression"] = compute_supervised_metrics(lr, X_test, y_test)

    # -----------------------------------------
    # Unsupervised models
    # -----------------------------------------
    # Isolation Forest
    if_model = IsolationForest(contamination=y.mean())
    if_model.fit(X_train)
    if_scores = -if_model.decision_function(X_test)
    results["Isolation Forest"] = compute_unsupervised_metrics(if_scores, y_test)

    # Local Outlier Factor
    lof = LocalOutlierFactor(n_neighbors=30, novelty=True)
    lof.fit(X_train)
    lof_scores = -lof.score_samples(X_test)
    results["Local Outlier Factor"] = compute_unsupervised_metrics(lof_scores, y_test)

    # One-Class SVM
    oc = OneClassSVM(kernel="rbf", gamma="scale")
    oc.fit(X_train)
    oc_scores = -oc.score_samples(X_test)
    results["One-Class SVM"] = compute_unsupervised_metrics(oc_scores, y_test)

    # -----------------------------------------
    # Show comparison table
    # -----------------------------------------
    st.subheader("📊 Model Performance Comparison")
    st.dataframe(pd.DataFrame(results).T)

    # -----------------------------------------
    # ROC Curve for Supervised Models
    # -----------------------------------------
    st.subheader("📈 ROC Curves (Supervised Models)")

    plt.figure(figsize=(7, 4))
    for name, model in [("RF", rf), ("GB", gb), ("LR", lr)]:
        y_prob = model.predict_proba(X_test)[:, 1]
        from sklearn.metrics import roc_curve
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        plt.plot(fpr, tpr, label=name)

    plt.plot([0, 1], [0, 1], "--")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.legend()
    st.pyplot(plt)

    # -----------------------------------------
    # LLM Interpretation
    # -----------------------------------------
    st.subheader("🧠 LLM Interpretation of Results")

    llm = init_llm(st.session_state["selected_llm"])

    summary_prompt = f"""
    Analyze the fraud model comparison results below:

    {pd.DataFrame(results).T.to_markdown()}

    Using fraud domain rules and ml_evaluation_metrics.md, explain:
    - Which model performs best and why
    - Which unsupervised model is most reliable
    - Risks of false negatives and false positives
    - Recommendations for operational use

    Provide a concise report.
    """

    with st.spinner("Generating analysis with LLM..."):
        llm_response = llm.invoke(summary_prompt)

    st.write(llm_response.content)
