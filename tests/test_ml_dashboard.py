import pytest
import pandas as pd
import numpy as np
from ml.models import train_isolation_forest, predict_iforest_scores

def test_isolation_forest_logic():
    # Create dummy data
    X = pd.DataFrame(np.random.randn(100, 5), columns=[f"col_{i}" for i in range(5)])
    
    # Train model
    model = train_isolation_forest(X, contamination=0.1)
    assert model is not None
    
    # Predict scores
    scores = predict_iforest_scores(model, X)
    assert len(scores) == 100
    assert isinstance(scores, np.ndarray)
    
    # Check anomaly detection logic
    threshold = np.percentile(scores, 90) # 10% contamination
    is_anomaly = (scores > threshold).astype(int)
    
    assert is_anomaly.sum() > 0 # Should find some anomalies (approx 10)
