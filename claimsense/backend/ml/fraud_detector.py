import numpy as np
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
import joblib
import os

MODEL_PATH = "ml/fraud_model.json"

def _train_default_model():
    """Train a demo fraud detection model with synthetic data."""
    np.random.seed(42)
    n = 2000

    # Features: claim_amount, days_since_policy, num_previous_claims,
    #           claim_type_encoded, incident_hour, amount_to_premium_ratio
    X = np.column_stack([
        np.random.exponential(50000, n),          # claim_amount
        np.random.randint(1, 1825, n),            # days_since_policy_start
        np.random.randint(0, 6, n),               # num_previous_claims
        np.random.randint(0, 2, n),               # claim_type (0=motor,1=health)
        np.random.randint(0, 24, n),              # incident_hour
        np.random.uniform(0.1, 10.0, n),          # amount_to_premium_ratio
    ])

    # Fraud label: higher amount + many previous claims + late night = likely fraud
    fraud_score = (
        (X[:, 0] > 200000).astype(float) * 0.4 +
        (X[:, 2] > 3).astype(float) * 0.3 +
        ((X[:, 4] < 6) | (X[:, 4] > 22)).astype(float) * 0.15 +
        (X[:, 5] > 5).astype(float) * 0.25 +
        np.random.uniform(0, 0.1, n)
    )
    y = (fraud_score > 0.45).astype(int)

    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=42
    )
    model.fit(X, y)
    os.makedirs("ml", exist_ok=True)
    model.save_model(MODEL_PATH)
    return model

def _load_model():
    if os.path.exists(MODEL_PATH):
        model = xgb.XGBClassifier()
        model.load_model(MODEL_PATH)
        return model
    return _train_default_model()

_model = None

def get_fraud_score(
    claim_amount: float,
    days_since_policy: int,
    num_previous_claims: int,
    claim_type: str,
    incident_hour: int,
    amount_to_premium_ratio: float
) -> dict:
    """Returns fraud probability score and flag."""
    global _model
    if _model is None:
        _model = _load_model()

    claim_type_encoded = 0 if claim_type.lower() == "motor" else 1
    features = np.array([[
        claim_amount,
        days_since_policy,
        num_previous_claims,
        claim_type_encoded,
        incident_hour,
        amount_to_premium_ratio
    ]])

    fraud_prob = float(_model.predict_proba(features)[0][1])
    is_fraud = fraud_prob > 0.55

    risk_level = "low"
    if fraud_prob > 0.75:
        risk_level = "high"
    elif fraud_prob > 0.55:
        risk_level = "medium"

    return {
        "fraud_score": round(fraud_prob, 4),
        "fraud_flagged": is_fraud,
        "risk_level": risk_level,
        "confidence": round(abs(fraud_prob - 0.5) * 2, 4)
    }
