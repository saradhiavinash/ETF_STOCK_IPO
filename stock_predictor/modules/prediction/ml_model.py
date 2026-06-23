"""
ml_model.py — Optional ML-based prediction layer
Uses RandomForest on technical + fundamental features
Train once, save to models/, load for inference.
"""

import os
import pickle
import numpy as np
import pandas as pd


MODEL_PATH = os.path.join(os.path.dirname(__file__), "../../../models/rf_model.pkl")


def build_feature_vector(tech: dict, fund_score: float, sent_score: float) -> list:
    """Build a flat feature vector from signal data."""
    return [
        tech.get("rsi", 50),
        1 if tech.get("macd") == "BULLISH" else -1,
        1 if tech.get("ema_trend") == "UPTREND" else -1,
        1 if tech.get("golden_cross") == "GOLDEN CROSS" else -1,
        fund_score,
        sent_score,
    ]


def predict_signal(feature_vector: list) -> str:
    """Load saved model and predict BUY/HOLD/SELL."""
    if not os.path.exists(MODEL_PATH):
        return "N/A (model not trained)"
    try:
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
        prediction = model.predict([feature_vector])[0]
        return prediction
    except Exception as e:
        return f"Error: {e}"
