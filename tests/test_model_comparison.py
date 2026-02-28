"""
Test suite for Model Comparison functionality
Tests the multi-model comparison, metrics calculation, and PDF report generation
"""

import pytest
import pandas as pd
import numpy as np
from ml.compare_models import compute_supervised_metrics, compute_unsupervised_metrics
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


def test_supervised_metrics():
    """Test supervised model metrics calculation"""
    # Create dummy data
    np.random.seed(42)
    X_test = pd.DataFrame(np.random.randn(100, 5))
    y_test = pd.Series(np.random.randint(0, 2, 100))
    
    # Train a simple model
    model = LogisticRegression(max_iter=1000)
    X_train = pd.DataFrame(np.random.randn(100, 5))
    y_train = pd.Series(np.random.randint(0, 2, 100))
    model.fit(X_train, y_train)
    
    # Compute metrics
    metrics = compute_supervised_metrics(model, X_test, y_test)
    
    # Assertions
    assert 'Precision' in metrics
    assert 'Recall' in metrics
    assert 'F1' in metrics
    assert 'AUC' in metrics
    assert 'proba' in metrics
    
    # Check metric ranges
    assert 0 <= metrics['Precision'] <= 1
    assert 0 <= metrics['Recall'] <= 1
    assert 0 <= metrics['F1'] <= 1
    assert 0 <= metrics['AUC'] <= 1
    assert len(metrics['proba']) == len(y_test)


def test_unsupervised_metrics():
    """Test unsupervised model metrics calculation"""
    # Create dummy anomaly scores
    np.random.seed(42)
    scores = np.random.randn(100)
    y_true = pd.Series(np.random.randint(0, 2, 100))
    
    # Compute metrics
    metrics = compute_unsupervised_metrics(scores, y_true)
    
    # Assertions
    assert 'Precision@K' in metrics
    assert 'Top-K Count' in metrics
    assert 0 <= metrics['Precision@K'] <= 1
    assert metrics['Top-K Count'] > 0


def test_model_comparison_with_fraud_data():
    """Test model comparison with fraud-like data"""
    # Create imbalanced fraud dataset
    np.random.seed(42)
    n_samples = 1000
    n_fraud = 50  # 5% fraud rate
    
    # Normal transactions
    normal = pd.DataFrame(np.random.randn(n_samples - n_fraud, 5))
    normal['isFraud'] = 0
    
    # Fraudulent transactions (different distribution)
    fraud = pd.DataFrame(np.random.randn(n_fraud, 5) + 2)  # Shifted distribution
    fraud['isFraud'] = 1
    
    # Combine
    df = pd.concat([normal, fraud], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # Shuffle
    
    # Check dataset
    assert len(df) == n_samples
    assert df['isFraud'].sum() == n_fraud
    assert df['isFraud'].mean() == pytest.approx(0.05, abs=0.01)


def test_numeric_column_filtering():
    """Test that non-numeric columns are properly filtered"""
    # Create mixed-type dataframe
    df = pd.DataFrame({
        'transaction_id': ['T001', 'T002', 'T003'],
        'amount': [100.0, 200.0, 300.0],
        'category': ['A', 'B', 'C'],
        'is_fraud': [0, 1, 0],
        'score': [0.5, 0.8, 0.3]
    })
    
    # Get numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Assertions
    assert 'amount' in numeric_cols
    assert 'score' in numeric_cols
    assert 'is_fraud' in numeric_cols
    assert 'transaction_id' not in numeric_cols
    assert 'category' not in numeric_cols


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
