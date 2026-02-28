# ml/data_prep.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

CATEGORICAL_COLS = ["type"]
DROP_COLS = ["nameOrig", "nameDest"]

def load_raw_data(csv_path: str | Path) -> pd.DataFrame:
    csv_path = Path(csv_path)
    logger.info(f"Loading raw data from {csv_path}")
    df = pd.read_csv(csv_path)
    logger.info(f"Loaded {df.shape[0]} rows, {df.shape[1]} columns")
    return df

def preprocess(df: pd.DataFrame):
    """Encode, drop IDs, scale numerics, split X/y."""
    df = df.copy()

    # Encode transaction type as integer
    if "type" in df.columns:
        df["type"] = df["type"].astype("category").cat.codes

    # Identifiers - Drop columns with ID or Name
    id_cols = [c for c in df.columns if any(p in c.lower() for p in ["id", "name"])]
    df.drop(columns=id_cols, inplace=True, errors='ignore')

    for col in DROP_COLS:
        if col in df.columns:
            df.drop(columns=[col], inplace=True)

    # Target - Look for common target names
    target_col = next((c for c in ["isFraud", "Fraudulent", "Class", "Target"] if c in df.columns), None)
    if not target_col:
        raise KeyError("Could not find a target column like 'isFraud' or 'Fraudulent'.")
    
    y = df[target_col].astype(int)
    X = df.drop(columns=[target_col])

    numeric_cols = X.columns
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )

    return X_train, X_test, y_train, y_test, scaler, numeric_cols
